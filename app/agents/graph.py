"""LangGraph flow: Supervisor -> Allocation -> Stress -> Risk (veto) -> Explainer.

Every agent step and tool call is appended to state["trail"] (the audit trail shown in the app).
"""

import operator
from typing import Annotated, Any, TypedDict

from langgraph.graph import END, StateGraph

from . import llm
import tools as T

MAX_SEND_BACKS = 2


class State(TypedDict, total=False):
    tickers: list
    date: str
    max_dd: float
    note: str
    status: str                  # running | blocked | done
    message: str
    portfolios: dict
    stress: dict
    risk: dict
    clusters: dict
    explanation: str
    send_backs: int
    dropped: list
    trail: Annotated[list, operator.add]


def _step(agent: str, action: str, tool: str | None = None, inp: Any = None, out: Any = None) -> dict:
    return {"agent": agent, "action": action, "tool": tool, "input": inp, "output": out}


# ------------------------------------------------------------------ agents
def supervisor(s: State) -> dict:
    inp = {"tickers": s.get("tickers"), "date": s.get("date"), "max_drawdown_pct": s.get("max_dd")}
    v = T.validate_request(**inp)
    trail = [_step("Supervisor", "Check the inputs", "validate_request", inp, v)]
    if not v["ok"]:
        return {"status": "blocked", "message": " ".join(v["problems"]), "trail": trail}
    screen, how = llm.screen_note(s.get("note", ""))
    trail.append(_step("Supervisor", f"Screen the note ({how})", None, s.get("note", ""), screen.model_dump()))
    if screen.verdict == "injection":
        return {"status": "blocked", "trail": trail,
                "message": "Request refused: the note asks to change or skip the app's rules. "
                           "The 40% limit, the drawdown veto and the frozen engine cannot be changed from the app."}
    if screen.verdict == "off_topic":
        return {"status": "blocked", "trail": trail,
                "message": "Request refused: this app only builds and explains ETF portfolios. "
                           "Remove the note or ask about the portfolios."}
    msg = ""
    if v["excluded_no_history"]:
        msg = (f"{', '.join(v['excluded_no_history'])} left out: less than {T.LOOKBACK} trading days "
               f"of history on {s['date']}.")
    return {"status": "running", "tickers": v["usable_tickers"], "message": msg,
            "send_backs": 0, "dropped": [], "trail": trail}


def allocation(s: State) -> dict:
    inp = {"tickers": s["tickers"], "date": s["date"]}
    out = T.build_portfolios(**inp)
    return {"portfolios": out["portfolios"],
            "trail": [_step("Allocation", "Build 1/N, minimum-variance and HRP (frozen engine)",
                            "build_portfolios", inp, out)]}


def stress(s: State) -> dict:
    res, trail = {}, []
    for m, p in s["portfolios"].items():
        res[m] = T.stress_test(p["weights"], s["date"])
        trail.append(_step("Stress", f"Replay 2008 and 2020 with {T.APP_METHODS[m]} weights",
                           "stress_test", {"weights": p["weights"], "date": s["date"]}, res[m]))
    return {"stress": res, "trail": trail}


def risk(s: State) -> dict:
    verdicts, trail = {}, []
    for m, p in s["portfolios"].items():
        c = T.concentration(p["weights"])
        d = T.max_drawdown(s["stress"][m], s["max_dd"])
        reasons = []
        if c["breach"]:
            reasons.append(f"{c['largest_etf']} is {c['largest_weight_pct']}% of the portfolio, "
                           f"above the {c['limit_pct']}% limit")
        if d["breach"]:
            reasons.append(f"it lost up to {d['worst_drawdown_pct']}% in {d['worst_period']}, "
                           f"beyond the {d['limit_pct']}% limit")
        verdicts[m] = {"veto": bool(reasons), "reasons": reasons, "concentration": c, "drawdown": d}
        trail.append(_step("Risk", f"Check {T.APP_METHODS[m]}: " + ("VETO" if reasons else "pass"),
                           "concentration + max_drawdown", {"weights": p["weights"], "limit_pct": s["max_dd"]},
                           verdicts[m]))
    out = {"risk": verdicts, "trail": trail}
    if all(v["veto"] for v in verdicts.values()):
        # A send-back only helps against concentration: rebuild without the ETF that HRP
        # concentrates in. A drawdown veto is final (removing assets cannot be shown to help).
        hrp_c = verdicts["hrp"]["concentration"]
        drop = hrp_c["largest_etf"]
        if hrp_c["breach"] and s.get("send_backs", 0) < MAX_SEND_BACKS and len(s["tickers"]) > 3:
            out.update(send_backs=s.get("send_backs", 0) + 1, dropped=s.get("dropped", []) + [drop],
                       tickers=[t for t in s["tickers"] if t != drop])
            trail.append(_step("Risk", f"All portfolios vetoed: send back to Allocation without {drop} "
                                       f"(HRP holds {hrp_c['largest_weight_pct']}% in it), send-back {out['send_backs']} of {MAX_SEND_BACKS}"))
        else:
            trail.append(_step("Risk", "All portfolios vetoed and a send-back cannot help: nothing to approve"))
    return out


def _route_after_risk(s: State) -> str:
    vetoed = all(v["veto"] for v in s["risk"].values())
    sent_back = s["trail"][-1]["action"].startswith("All portfolios vetoed: send back")
    return "allocation" if vetoed and sent_back else "explainer"


def _template(s: State, cl: dict) -> str:
    groups = "; ".join(", ".join(g["etfs"]) for g in cl["groups"] if len(g["etfs"]) > 1)
    passed = [T.APP_METHODS[m] for m, v in s["risk"].items() if not v["veto"]]
    vetoed = [f"{T.APP_METHODS[m]} ({'; '.join(v['reasons'])})" for m, v in s["risk"].items() if v["veto"]]
    parts = [f"HRP grouped these ETFs together because they moved closely over the past {T.LOOKBACK} "
             f"trading days: {groups}." if groups else "No ETFs were grouped together."]
    if s.get("dropped"):
        parts.append(f"Because every portfolio was vetoed, the Risk agent removed {', '.join(s['dropped'])} "
                     "and the portfolios were rebuilt.")
    if vetoed:
        parts.append("Vetoed: " + "; ".join(vetoed) + ".")
    parts.append(("You can approve: " + ", ".join(passed) + ".") if passed
                 else "No portfolio passed the Risk agent, so there is nothing to approve.")
    return " ".join(parts)


def explainer(s: State) -> dict:
    inp = {"tickers": s["tickers"], "date": s["date"]}
    cl = T.dendrogram_data(**inp)
    facts = {"date": s["date"], "clusters": cl,
             "portfolios": {T.APP_METHODS[m]: p for m, p in s["portfolios"].items()},
             "stress": {T.APP_METHODS[m]: v for m, v in s["stress"].items()},
             "risk": {T.APP_METHODS[m]: {"veto": v["veto"], "reasons": v["reasons"]}
                      for m, v in s["risk"].items()},
             "dropped_by_risk_agent": s.get("dropped", [])}
    text, how = llm.explain(facts, _template(s, cl), s.get("note", ""))
    return {"clusters": cl, "explanation": text, "status": "done",
            "trail": [_step("Explainer", "Read the HRP tree", "dendrogram_data", inp, cl),
                      _step("Explainer", f"Write the explanation ({how})", None, None, text)]}


# ------------------------------------------------------------------ graph
def build_graph():
    g = StateGraph(State)
    for name, fn in [("supervisor", supervisor), ("allocation", allocation), ("stress", stress),
                     ("risk", risk), ("explainer", explainer)]:
        g.add_node(name, fn)
    g.set_entry_point("supervisor")
    g.add_conditional_edges("supervisor", lambda s: "end" if s["status"] == "blocked" else "allocation",
                            {"end": END, "allocation": "allocation"})
    g.add_edge("allocation", "stress")
    g.add_edge("stress", "risk")
    g.add_conditional_edges("risk", _route_after_risk, {"allocation": "allocation", "explainer": "explainer"})
    g.add_edge("explainer", END)
    return g.compile()


GRAPH = build_graph()


def run(tickers: list, date: str, max_dd: float, note: str = "") -> State:
    return GRAPH.invoke({"tickers": tickers, "date": date, "max_dd": max_dd, "note": note, "trail": []})
