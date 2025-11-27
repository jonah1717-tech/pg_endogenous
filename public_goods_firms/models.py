from otree.api import *


doc = """
Public Good Provision with Endogenous Groups
(Exogenous treatments T1 & T2 implemented here; endogenous will be added next.)
"""


class C(BaseConstants):
    NAME_IN_URL = 'public_goods_firms'
    PLAYERS_PER_GROUP = None  # we will group manually
    NUM_ROUNDS = 30

    ENDOWMENT = 8             # effort units per period
    CONVERSION_RATE = 0.09    # points -> dollars

    # Constant-returns MPCRs (Table 2) by firm size n
    # index = firm size; 0 and 1 unused
    MPCR_CONSTANT = [
        0.0,   # 0
        0.0,   # 1
        0.65,  # 2
        0.55,  # 3
        0.49,  # 4
        0.45,  # 5
        0.42,  # 6
    ]

    # For the increasing-returns treatments (T2/T4):
    # production function f(E) = a * E^b
    A_INCREASING = 0.2496
    B_INCREASING = 1.5952


class Subsession(BaseSubsession):
    def creating_session(self):
        """
        Exogenous treatments:
        - 3 blocks of 10 rounds: [1..10], [11..20], [21..30]
        - In each block, create firms of sizes 2,3,4,5,6 (for 20 players).
        - Keep firms fixed within each 10-round block.
        """

        import random

        formation = self.session.config.get('group_formation', 'exogenous')
        players = self.get_players()

        if formation == 'exogenous':
            if self.round_number in [1, 11, 21]:
                # start of a new 10-round block
                num_players = len(players)
                base_sizes = [2, 3, 4, 5, 6]

                # This assumes num_players == sum(base_sizes) == 20
                if num_players != sum(base_sizes):
                    # fall back to one big group if someone tests with wrong N
                    self.group_randomly()
                    return

                random.shuffle(players)
                matrix = []
                idx = 0
                for size in base_sizes:
                    matrix.append(players[idx: idx + size])
                    idx += size

                self.set_group_matrix(matrix)

            else:
                # copy grouping within the 10-round block
                if self.round_number <= 10:
                    self.group_like_round(1)
                elif self.round_number <= 20:
                    self.group_like_round(11)
                else:
                    self.group_like_round(21)

        else:
            # endogenous (T3/T4) – to be implemented later
            self.group_randomly()

    def vars_for_admin_report(self):
        return {}


class Group(BaseGroup):
    total_effort = models.IntegerField(initial=0)
    firm_size = models.IntegerField(initial=0)
    per_capita_points = models.FloatField(initial=0)


class Player(BasePlayer):
    # decision variable
    effort_to_firm = models.IntegerField(
        min=0,
        max=C.ENDOWMENT,
        label="How many units of effort do you want to allocate to your firm?",
    )

    payoff_points = models.FloatField(initial=0)


# ---------- Payoff logic ----------

def set_payoffs(group: Group):
    players = group.get_players()
    n = len(players)

    group.firm_size = n
    total_eff = sum(p.effort_to_firm for p in players)
    group.total_effort = total_eff

    if n == 0:
        group.per_capita_points = 0
        return

    returns_type = group.session.config.get('returns_type', 'constant')

    if returns_type == 'constant':
        alpha = C.MPCR_CONSTANT[n]
        per_capita_from_firm = alpha * total_eff

    else:
        # increasing returns: f(E) = a * E^b shared equally
        if total_eff > 0:
            a = C.A_INCREASING
            b = C.B_INCREASING
            total_points = a * (total_eff ** b)
            per_capita_from_firm = total_points / n
        else:
            per_capita_from_firm = 0

    group.per_capita_points = per_capita_from_firm

    for p in players:
        effort_self = C.ENDOWMENT - p.effort_to_firm
        points_from_self = effort_self  # 1 point per unit
        p.payoff_points = points_from_self + per_capita_from_firm
        p.payoff = p.payoff_points
