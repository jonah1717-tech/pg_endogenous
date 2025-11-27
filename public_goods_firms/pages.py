from otree.api import *
from .models import C, Subsession, Group, Player, set_payoffs


class Intro(Page):
    def is_displayed(self):
        return self.player.round_number == 1

    def vars_for_template(self):
        return dict(
            num_rounds=C.NUM_ROUNDS,
        )


class EffortDecision(Page):
    form_model = 'player'
    form_fields = ['effort_to_firm']

    timeout_seconds = 60

    def vars_for_template(self):
        return dict(
            endowment=C.ENDOWMENT,
        )

    def error_message(self, values):
        x = values['effort_to_firm']
        if x is None:
            return "Please enter a number between 0 and 8."


class Results(Page):
    timeout_seconds = 30

    def before_next_page(self):
        if self.player.id_in_group == 1:
            set_payoffs(self.player.group)

    def vars_for_template(self):
        g = self.player.group
        return dict(
            effort_to_firm=self.player.effort_to_firm,
            effort_self=C.ENDOWMENT - self.player.effort_to_firm,
            firm_size=g.firm_size,
            total_effort=g.total_effort,
            per_capita_points=g.per_capita_points,
            payoff_points=self.player.payoff_points,
        )


page_sequence = [Intro, EffortDecision, Results]
