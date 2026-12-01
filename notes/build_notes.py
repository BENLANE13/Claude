# Builds the Midterm 4 note sheet (HTML page + Word file) from one source.
import re, html, subprocess, pathlib

EXAM = ("25 multiple-choice questions: about 11 on Chapter 11 and 7 each on Chapters 12 and 13. "
        "About half need calculations; the rest are lighter math or conceptual. Closed book, formulas provided.")

PROVIDED = [
 "Derivative: d(c + a·x^b)/dx = a·b·x^(b−1). Partial derivatives work the same way. Product rule (fg)′ = f′g + fg′. Chain rule h′(x) = f′(g(x))·g′(x).",
 "Lerner index L = (p − MC)/p. Market share MS₁ = Q₁/(Q₁ + Q₂).",
 "A payment x received one period from today is worth x/(1 + r) today. A payment x every period starting next period is worth x/r.",
 "Expected value E[x] = p₁x₁ + … + pₙxₙ. Expected utility E[u(x)] = p₁u(x₁) + … + pₙu(xₙ). E[Profit] = E[Revenue − Cost].",
]

# Each unit: list of (heading, [bullets]); a bullet is a string or (string, [sub-bullets]).
UNITS = [
("11", "Dynamic Games", [
 ("Trees and strategies", [
   "Simultaneous (static) games use a payoff matrix. Sequential (dynamic) games use a game tree: root, decision nodes, branches, leaves (payoffs, first mover's number first).",
   "A strategy is a complete plan: what you do at EVERY node you might face, even nodes never reached. Write the follower's whole plan (her move at each node), not just the move that happens.",
   "Number of strategies = the product of the number of actions at each of the player's decision nodes.",
   "Nash equilibrium (NE): each strategy is a best response to the others. In a tree it can rest on an empty threat.",
   "Subgame perfect equilibrium (SPE): each strategy is best at every decision node. Every SPE is a NE, but not every NE is an SPE. A profile that gives the right path can still fail if a move at an unreached node is not optimal.",
 ]),
 ("Backward induction", [
   ("Recipe:", [
     "Start at the last mover and pick her best payoff at each of her nodes.",
     "Step back: the earlier player picks the best branch knowing those replies.",
     "Repeat to the root. The chosen path with the full plans is the SPE.",
   ]),
   "Sequential game given as a matrix: the second mover best responds to each row (or column) using her own payoff; the first mover then picks the row with his highest payoff after those replies. If the roles are reversed, swap them.",
   "Moving first is not always an advantage. Compare the two SPE payoffs.",
 ]),
 ("Credible and empty threats", [
   "Test: if the other player ignores my threat, would I really want to carry it out? Yes means credible. No means empty.",
   "A player has an incentive to threaten when a believed threat would change the opponent's choice in her favor. The threat is credible only if the threatened action is her best reply at that node.",
   "Entry deterrence: the entrant moves first. A price-war threat is credible only if a price war pays the incumbent more than accommodating after entry. Credible means the entrant stays out. Extra capacity lowers the cost of war and makes the threat credible.",
 ]),
 ("Stackelberg (leader and follower)", [
   "The leader picks Q₁ first; the follower observes it, then picks Q₂. Solve backward.",
   ("Steps:", [
     "Turn demand into inverse demand: P = a − b(Q₁ + Q₂).",
     "Follower: write profit, take the derivative with respect to Q₂, set it to 0. This gives her best response Q₂(Q₁).",
     "Leader: substitute Q₂(Q₁) into his own profit (Q₂ is NOT a constant to him), take the derivative, set to 0, solve for Q₁.",
     "Then Q₂, the price, profits and market share MS₁ = Q₁/(Q₁ + Q₂).",
   ]),
   "SPE is written as the leader's quantity and the follower's rule (Q₂ as a function of Q₁), not just the numbers.",
   "Leader produces more than in Cournot and the follower less. The leader usually earns more, unless the follower's cost is much lower.",
 ]),
 ("Pirates (voting by backward induction)", [
   "Start with the last two pirates: the second-to-last keeps everything because a tie passes.",
   "Each proposer needs half of the remaining pirates (a tie passes), including himself. He buys the extra votes with 1 coin each from pirates who would get 0 under the next proposer. Indifferent pirates vote against, so give them 1, not 0.",
 ]),
 ("Bargaining", [
   "The responder accepts any offer that beats what she gets by rejecting.",
   "Take-it-or-leave-it: the proposer offers just enough to make the responder accept, and keeps the rest. If the proposer has his own outside option (such as a lawyer sale), compare it with his best acceptable offer.",
   "With a counteroffer round, compare accepting now with the best counteroffer later. The ability to counteroffer gives the second player bargaining power.",
 ]),
 ("Present value", [
   "x one period from now is worth x/(1 + r). A payment x every period forever, starting next period, is worth x/r.",
   "Compare actions by today's payment plus the present value of later payments. A higher r makes the future worth less.",
 ]),
 ("Repeated games", [
   ("Infinite game, grim trigger (cooperate until someone cheats, then play the stage-game NE forever):", [
     "PV(cooperate) = cooperative payoff + cooperative payoff / r.",
     "PV(deviate) = cheat payoff today + punishment payoff / r.",
     "Cooperate if (cooperate − punishment)/r ≥ (cheat − cooperate). This gives a cutoff r ≤ …",
     "Cooperation is a NE only if EVERY player satisfies it, so use the smaller cutoff.",
   ]),
   "Finite game, known end, ONE stage-game NE: play that NE every round. Zero cooperation. The interest rate does not matter.",
   ("Finite game with TWO or more stage-game NE: promise the good NE as a reward and threaten the bad NE as punishment.", [
     "Follow: cooperate payoff + good NE payoff/(1 + r). Deviate: cheat payoff + bad NE payoff/(1 + r).",
     "Both later outcomes must be NE of the stage game, so the threat is credible.",
   ]),
   "Uncertain end: if the game continues with probability δ, then δ = 1/(1 + r), so r = (1 − δ)/δ. Compare r with the cooperation cutoff.",
 ]),
]),
("12", "Asymmetric Information", [
 ("Two kinds of hidden information", [
   "Hidden information (before the deal) is adverse selection. Fixes: signaling and screening.",
   "Hidden action (after the deal) is moral hazard. Fixes: deductibles, co-pays, monitoring.",
 ]),
 ("Classifying cases", [
   "Adverse selection: the people most eager to buy are the costliest to serve, so the firm raises price and pushes out good risks. Cases: unhealthy people wanting health insurance, unskilled drivers buying extra auto insurance, the market for used cars.",
   "Moral hazard: someone takes a riskier or lazier action because they do not bear the full cost. Cases: insured people taking more risk, managers who cannot observe workers' actions, firms that expect a bailout taking risky projects.",
   "Neither: preferences are not hidden information. Risk-averse people wanting insurance and risk-loving people not buying it are NOT adverse selection. Observable effort is not moral hazard.",
   "Group health insurance reduces adverse selection. Banning the sharing of credit histories makes lenders raise rates and lend to more bad risks.",
 ]),
 ("Lemons (buyers cannot see quality)", [
   "Buyers pay the expected value of the cars they expect to find: E(value) = Σ (share of each type) × (buyer's value).",
   "Sellers whose minimum price is above that price leave the market. Average quality falls, so the price falls, and more sellers leave. Bad cars drive out good cars, which is inefficient.",
   "Check each seller type: does the price cover her minimum? If yes she sells.",
 ]),
 ("Signaling and screening", [
   "Signaling: the informed side moves first with a costly action (a warranty, a degree). Screening: the uninformed side moves first and designs the offer so each type picks differently.",
   "A signal works only if it is costly and cheaper for the high type. Cheap talk is not credible.",
 ]),
 ("Separating range (education or warranty threshold y*)", [
   "High type must want the signal: payoff with ≥ payoff without. This gives a maximum for y*.",
   "Low type must NOT want it: payoff with ≤ payoff without. This gives a minimum for y*.",
   "Answer = the range between them. Education shortcut: wage gain / low cost per year ≤ y* ≤ wage gain / high cost per year.",
   "A one-time fee paid by everyone is subtracted from both types. A per-year payment adds to the wage. A fee does not separate the types by itself.",
   "Warranty: the high-quality firm offers it if profit with ≥ profit without. The low-quality firm must not copy: profit with ≤ profit without.",
   "If the wage gain is large relative to both costs, both types get the degree (no separation). If the requirement is too costly, nobody gets it (no separation).",
   "Reading a signal: a worker takes the action only if the gain exceeds her cost. If one worker chooses effort by setting marginal benefit = marginal cost, solve for the type from her observed choice.",
 ]),
 ("Moral hazard and insurance (expected utility)", [
   ("Expected utility = Σ probability × u(income in that state), with u(I) = √I.", [
     "Income in a state = income − cost of care (gym, safety program) − premium (always paid if insured) − bill or co-pay (only if sick or hit).",
     "Uninsured and sick: pay the full doctor bill. Insured and sick: pay only the co-pay or deductible.",
   ]),
   "Fair premium = the insurer's expected payout for the behavior the customer chooses.",
   "Full insurance makes careful behavior unprofitable. The customer stops, the probability of loss rises, and the insurer loses money. This is moral hazard.",
   "A co-pay or deductible fixes it if EU(careful, insured) ≥ EU(careless, insured). Too low a co-pay does not fix it. Too high a co-pay may make him not buy.",
   "Does he buy? Compare his best insured option with his best uninsured option.",
   "Every tool (co-pay, deductible, higher premiums after tickets, tracking apps) trades some insurance for better incentives.",
 ]),
]),
("13", "Incentives and Contracts", [
 ("Key terms", [
   "Principal = owner. Agent = worker. Contract = pay based on what the principal can observe.",
   "Participation constraint (PC): the agent's payoff ≥ his outside option, so he signs.",
   "Incentive compatibility (IC): the action the principal wants pays at least as much as any other action. You cannot order effort; you can only make it his best choice.",
   "Cheapest contract: write both constraints and make them bind (hold with =).",
 ]),
 ("Bigger pie versus bigger slice", [
   "Hourly wage: the owner picks the wage w first; the worker then picks hours (marginal benefit to him = marginal cost). The owner substitutes the worker's reaction into her own profit and maximizes. Hours and total surplus end up below the efficient level: the owner gives up a bigger pie to keep a bigger slice.",
   "Renting: the owner charges a fixed rent R and the worker keeps all revenue. The worker picks the efficient effort. The highest rent he accepts = his surplus before rent (his outside option is 0). The owner captures it all, like a two-part tariff.",
 ]),
 ("Constraints with certain outcomes", [
   "IC: pay after the wanted outcome − cost of effort ≥ pay after the other outcome. This is a condition on the gap w_H − w_L.",
   "PC: pay after the wanted outcome − cost of effort ≥ outside option.",
   "Check a given contract by testing IC and PC separately. Incentives come from the gap, not the level of pay.",
 ]),
 ("Constraints with luck (risk-neutral worker)", [
   "Let p_H and p_L be the chances of high revenue under high and low effort.",
   "IC: p_H·w_H + (1 − p_H)·w_L − cost ≥ p_L·w_H + (1 − p_L)·w_L. This simplifies to (w_H − w_L) ≥ cost / (p_H − p_L).",
   "PC: p_H·w_H + (1 − p_H)·w_L − cost ≥ outside option.",
   "Cheapest contract: both bind. Use w_H = w_L + (IC gap) in the PC and solve.",
   "Revenue share x: IC: x·E[rev | high] − cost ≥ x·E[rev | low]. PC: x·E[rev | high] − cost ≥ outside option. Take the larger of the two cutoffs. Firm profit = (1 − x)·E[rev | high].",
   "A flat payment as a share of revenue is the same as a bonus per unit: solve for the minimum share that makes high effort optimal.",
 ]),
 ("Risk aversion and limited liability", [
   "Risk-averse worker (for example u = √wage): write IC and PC in utility terms. Incentives put risk on him, and risk costs money. The extra expected pay is a risk premium. He needs a larger share than a risk-neutral worker.",
   "Limited liability: pay cannot be below 0. Without the floor the cheapest contract may need a negative payment after bad news. With the floor set w_L = 0 and raise w_H to meet the IC. The worker keeps a rent (expected pay − cost > outside option) because you cannot punish, only reward.",
   "Renting the firm needs money upfront, so limited liability can block it. Workers also dislike risk. These are the two reasons not everyone is an entrepreneur.",
 ]),
 ("Bonus per unit of output (the calculation questions)", [
   ("Recipe:", [
     "Agent: maximize income − cost of effort. Income = b × output. Take the derivative in e, set to 0, get e*(b).",
     "Output as a function of b: plug e*(b) into the production function. With several workers, total Q = number of workers × each worker's output.",
     "Principal: profit = revenue − b·Q − other costs. Revenue = price × Q, or P(Q)·Q if the firm faces a demand curve.",
     "Take the derivative in b, set to 0, solve for b*. Then back out e, Q, price and profit.",
   ]),
   "If the bonus is paid only with probability π (the company might go bankrupt), multiply b by π in the agent's utility.",
   "If output is random, use expected output E[Q] in the agent's utility and the principal's profit.",
   "Choosing hours: if a worker makes k units per hour, Q = k·H, and his cost is in hours.",
 ]),
 ("Fines (government and a firm)", [
   "Moral hazard: the government sees accidents, not safety effort. The firm picks high safety if (cost of safety + p_high × F) ≤ p_low × F.",
   "Minimum fine F = cost of safety / (p_low − p_high). There is no participation constraint, because the firm cannot refuse the law.",
   "If safety s lowers the accident chance continuously, maximize −(accident chance)·F − cost of s and solve for the fine that gives the target accident rate.",
 ]),
 ("Relational contracts and efficiency wages", [
   "Relational contract: a promise backed by the value of the continuing relationship, with no outside enforcement. It works like a grim trigger: both sides follow it if they are sufficiently patient (a low interest rate), not impatient.",
   "Efficiency wage: a wage ABOVE the market-clearing wage. Losing the job then hurts, so workers do not shirk. It can also attract better applicants. A wage at or below the market wage is not an efficiency wage.",
   "It works only when there is unemployment. With no unemployment a fired worker finds another job at once and the penalty is small.",
 ]),
])
]

# ---------- renderers ----------
def inline(t):
    return html.escape(t)

def li_html(b):
    if isinstance(b, tuple):
        head, subs = b
        return f"<li>{inline(head)}<ul>{''.join(li_html(x) for x in subs)}</ul></li>"
    return f"<li>{inline(b)}</li>"

def md_items(bullets, depth=0):
    out=[]
    for b in bullets:
        pad="    "*depth
        if isinstance(b, tuple):
            out.append(f"{pad}- {b[0]}")
            out += md_items(b[1], depth+1)
        else:
            out.append(f"{pad}- {b}")
    return out

def build_md():
    L=["---","title: ECON 351 Midterm 4 Note Sheet","subtitle: Chapters 11, 12 and 13","---","",
       f"**Exam:** {EXAM}","","**Formulas the exam gives you:**",""]
    L += [f"- {x}" for x in PROVIDED]
    for num,title,secs in UNITS:
        L += ["", f"# Unit {num}: {title}", ""]
        for h,bul in secs:
            L += [f"## {h}", ""] + md_items(bul) + [""]
    return "\n".join(L)

def build_html():
    nav = "".join(f'<a href="#unit-{n}" data-go="unit-{n}">Unit {n}<span>{html.escape(t)}</span></a>' for n,t,_ in UNITS)
    prov = "".join(f"<li>{inline(x)}</li>" for x in PROVIDED)
    body=[]
    for num,title,secs in UNITS:
        sec_html="".join(f"<section class='blk'><h3>{html.escape(h)}</h3><ul>{''.join(li_html(b) for b in bul)}</ul></section>" for h,bul in secs)
        body.append(f"<section class='unit' id='unit-{num}'><div class='uh'><span class='num'>{num}</span><h2>{html.escape(title)}</h2></div><div class='cols'>{sec_html}</div></section>")
    return TEMPLATE.replace("%%NAV%%",nav).replace("%%EXAM%%",html.escape(EXAM)).replace("%%PROV%%",prov).replace("%%BODY%%","\n".join(body))

TEMPLATE = open("template.html").read()

if __name__=="__main__":
    pathlib.Path("note_sheet.md").write_text(build_md())
    pathlib.Path("note_sheet.html").write_text(build_html())
    subprocess.run(["pandoc","note_sheet.md","-o","Midterm4_Note_Sheet.docx"],check=True)
    print("built")
