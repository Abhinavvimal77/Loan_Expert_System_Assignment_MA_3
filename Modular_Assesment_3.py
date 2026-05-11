"""
=============================================================================
  Rule-Based Expert System for Loan Approval
  IHC – Artificial Intelligence for Real-World Application (AI)
  Modular Assignment No. 3
=============================================================================

  Topic: Rule-based Systems, Inference and Deduction
  System: Implements Forward Chaining + Backward Chaining with
          Conflict Resolution (Decision Precedence > Priority > Specificity)
=============================================================================
"""


# =============================================================================
# 1. KNOWLEDGE BASE — RULE DEFINITIONS
# =============================================================================

# Rules are encoded as dictionaries with:
#   id          : rule identifier
#   priority    : High=3, Medium=2, Low=1  (from assignment)
#   specificity : number of conditions (more conditions = more specific)
#   consequent  : the THEN conclusion
#   description : human-readable antecedent
#   conditions  : callable lambda that evaluates the IF part

RULES = [
    {
        'id': 'R1',
        'priority': 3,       # High
        'specificity': 2,
        'consequent': 'Approve Loan',
        'description': 'income > 60,000 AND credit_score > 750',
        'conditions': lambda a: a['income'] > 60000 and a['credit_score'] > 750,
    },
    {
        'id': 'R2',
        'priority': 2,       # Medium
        'specificity': 3,
        'consequent': 'Approve with Conditions',
        'description': '40,000 <= income <= 60,000 AND credit_score > 700 AND existing_debt = None',
        'conditions': lambda a: (40000 <= a['income'] <= 60000
                                 and a['credit_score'] > 700
                                 and a['existing_debt'] == 'None'),
    },
    {
        'id': 'R3',
        'priority': 3,       # High
        'specificity': 2,
        'consequent': 'Reject Loan',
        'description': 'credit_score <= 650 AND existing_debt = High',
        'conditions': lambda a: a['credit_score'] <= 650 and a['existing_debt'] == 'High',
    },
    {
        'id': 'R4',
        'priority': 3,       # High
        'specificity': 1,
        'consequent': 'Reject Loan',
        'description': 'employment_status = Unemployed',
        'conditions': lambda a: a['employment_status'] == 'Unemployed',
    },
    {
        'id': 'R5',
        'priority': 1,       # Low
        'specificity': 2,
        'consequent': 'Manual Review',
        'description': '30,000 <= income <= 50,000 AND 600 <= credit_score <= 700',
        'conditions': lambda a: (30000 <= a['income'] <= 50000
                                 and 600 <= a['credit_score'] <= 700),
    },
    {
        'id': 'R6',
        'priority': 3,       # High
        'specificity': 1,
        'consequent': 'Reject Loan',
        'description': 'age < 21',
        'conditions': lambda a: a['age'] < 21,
    },
    {
        'id': 'R7',
        'priority': 1,       # Low
        'specificity': 2,
        'consequent': 'Manual Review',
        'description': 'dependents > 3 AND income < 45,000',
        'conditions': lambda a: a['dependents'] > 3 and a['income'] < 45000,
    },
    {
        'id': 'R8',
        'priority': 1,       # Low
        'specificity': 2,
        'consequent': 'Manual Review',
        'description': 'employment_duration < 1 year AND credit_score < 700',
        'conditions': lambda a: a['employment_duration'] < 1 and a['credit_score'] < 700,
    },
]


# =============================================================================
# 2. APPLICANT DATASET
# =============================================================================

APPLICANTS = [
    {
        'id': 'A1', 'income': 70000, 'credit_score': 760,
        'employment_status': 'Employed', 'employment_duration': 5,
        'age': 30, 'dependents': 2, 'existing_debt': 'Low',
    },
    {
        'id': 'A2', 'income': 50000, 'credit_score': 720,
        'employment_status': 'Employed', 'employment_duration': 2,
        'age': 25, 'dependents': 1, 'existing_debt': 'None',
    },
    {
        'id': 'A3', 'income': 35000, 'credit_score': 640,
        'employment_status': 'Employed', 'employment_duration': 0.5,
        'age': 23, 'dependents': 4, 'existing_debt': 'Medium',
    },
    {
        'id': 'A4', 'income': 20000, 'credit_score': 580,
        'employment_status': 'Employed', 'employment_duration': 3,
        'age': 22, 'dependents': 2, 'existing_debt': 'High',
    },
    {
        'id': 'A5', 'income': 55000, 'credit_score': 680,
        'employment_status': 'Unemployed', 'employment_duration': 0,
        'age': 28, 'dependents': 2, 'existing_debt': 'Low',
    },
]


# =============================================================================
# 3. CONFLICT RESOLUTION STRATEGY
# =============================================================================
# When multiple rules fire simultaneously, resolve conflicts in this order:
#   1. Decision Precedence  — Reject > Approve > Approve w/ Conditions > Manual Review
#   2. Rule Priority        — High (3) > Medium (2) > Low (1)
#   3. Specificity          — More conditions = more specific = preferred

DECISION_RANK = {
    'Reject Loan':             3,
    'Approve Loan':            2,
    'Approve with Conditions': 1,
    'Manual Review':           0,
}

PRIORITY_MAP = {3: 'High', 2: 'Medium', 1: 'Low'}


def resolve_conflicts(fired_rules):
    """
    Given a list of fired rules, return the winning rule using:
    Decision Precedence → Rule Priority → Specificity
    """
    return max(
        fired_rules,
        key=lambda r: (
            DECISION_RANK[r['consequent']],
            r['priority'],
            r['specificity'],
        )
    )


# =============================================================================
# 4. FORWARD CHAINING ENGINE
# =============================================================================

def forward_chaining(applicant):
    """
    Data-driven inference: evaluate all rules against applicant facts.
    Returns: (final_decision, fired_rules, winning_rule, trace_log)
    """
    trace = []
    trace.append(f"  [FC] Starting Forward Chaining for Applicant {applicant['id']}")
    trace.append(f"  [FC] Evaluating {len(RULES)} rules against working memory...")

    fired = []
    for rule in RULES:
        result = rule['conditions'](applicant)
        status = "FIRED" if result else "not fired"
        trace.append(f"       {rule['id']}: [{status}]  IF {rule['description']}")
        if result:
            fired.append(rule)

    if not fired:
        trace.append("  [FC] No rules fired. No decision reached.")
        return 'No Decision', [], None, trace

    trace.append(f"\n  [FC] Rules that fired: {[r['id'] for r in fired]}")

    if len(fired) == 1:
        winner = fired[0]
        trace.append(f"  [FC] Single rule fired — no conflict. Decision: {winner['consequent']}")
    else:
        trace.append(f"  [FC] CONFLICT DETECTED: {len(fired)} rules fired simultaneously.")
        trace.append("  [FC] Applying conflict resolution: Precedence > Priority > Specificity")
        winner = resolve_conflicts(fired)
        trace.append(f"  [FC] Winning rule: {winner['id']} "
                     f"(Precedence={DECISION_RANK[winner['consequent']]}, "
                     f"Priority={PRIORITY_MAP[winner['priority']]}, "
                     f"Specificity={winner['specificity']})")
        trace.append(f"  [FC] Decision: {winner['consequent']}")

    return winner['consequent'], fired, winner, trace


# =============================================================================
# 5. BACKWARD CHAINING ENGINE
# =============================================================================

def backward_chaining(applicant, hypothesis):
    """
    Goal-driven inference: test whether a specific hypothesis (decision) is
    supported by the applicant's facts.
    Returns: (proved: bool, supporting_rules, trace_log)
    """
    trace = []
    trace.append(f"  [BC] Goal: Prove hypothesis = '{hypothesis}' for Applicant {applicant['id']}")
    trace.append(f"  [BC] Scanning rules whose consequent matches the goal...")

    supporting = []
    for rule in RULES:
        if rule['consequent'] == hypothesis:
            result = rule['conditions'](applicant)
            status = "SATISFIES conditions" if result else "conditions NOT met"
            trace.append(f"       {rule['id']}: {status}  — IF {rule['description']}")
            if result:
                supporting.append(rule)

    if supporting:
        trace.append(f"  [BC] Hypothesis PROVED by: {[r['id'] for r in supporting]}")
    else:
        trace.append(f"  [BC] Hypothesis CANNOT be proved. No supporting rules.")

    return bool(supporting), supporting, trace


# =============================================================================
# 6. MAIN INFERENCE ENGINE — RUN & REPORT
# =============================================================================

def divider(char='=', width=72):
    print(char * width)

def run_system():
    print()
    divider()
    print("  RULE-BASED EXPERT SYSTEM FOR LOAN APPROVAL")
    print("  IHC – Artificial Intelligence for Real-World Application (AI)")
    print("  Modular Assignment No. 3")
    divider()

    all_decisions = []

    # ── FORWARD CHAINING ─────────────────────────────────────────────────────
    print("\n" + "─" * 72)
    print("  PHASE 1 — FORWARD CHAINING (Data-Driven Inference)")
    print("─" * 72)

    for app in APPLICANTS:
        print(f"\n  Applicant {app['id']}:")
        print(f"    Income: {app['income']:,}  |  Credit Score: {app['credit_score']}  |"
              f"  Employment: {app['employment_status']} ({app['employment_duration']} yr)  |"
              f"  Age: {app['age']}  |  Dependents: {app['dependents']}  |"
              f"  Debt: {app['existing_debt']}")
        print()

        decision, fired, winner, trace = forward_chaining(app)
        for line in trace:
            print(line)
        print(f"\n  >>> FINAL DECISION (A{app['id'][1:]}): {decision}")
        print("  " + "·" * 68)

        all_decisions.append({
            'applicant': app['id'],
            'decision': decision,
            'rules_fired': [r['id'] for r in fired],
            'winner': winner['id'] if winner else 'N/A',
            'conflict': len(fired) > 1,
        })

    # ── BACKWARD CHAINING ────────────────────────────────────────────────────
    print("\n" + "─" * 72)
    print("  PHASE 2 — BACKWARD CHAINING (Goal-Driven Inference)")
    print("─" * 72)

    hypotheses = ['Approve Loan', 'Approve with Conditions', 'Reject Loan', 'Manual Review']

    for app in APPLICANTS:
        print(f"\n  Applicant {app['id']}:")
        for hyp in hypotheses:
            proved, supporting, trace = backward_chaining(app, hyp)
            for line in trace:
                print(line)
            result_str = f"PROVED [{', '.join(r['id'] for r in supporting)}]" if proved else "NOT PROVED"
            print(f"  >>> '{hyp}': {result_str}")
        print("  " + "·" * 68)

    # ── SUMMARY TABLE ────────────────────────────────────────────────────────
    print("\n" + "─" * 72)
    print("  SUMMARY OF DECISIONS")
    print("─" * 72)
    print(f"\n  {'Applicant':<12} {'Rules Fired':<22} {'Conflict':<10} {'Winner':<8} {'Decision'}")
    print("  " + "-" * 68)
    for d in all_decisions:
        print(f"  {d['applicant']:<12} {str(d['rules_fired']):<22} "
              f"{'Yes' if d['conflict'] else 'No':<10} {d['winner']:<8} {d['decision']}")

    divider()
    print("  System run complete.")
    divider()
    print()


if __name__ == "__main__":
    run_system()
