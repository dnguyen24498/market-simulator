from django.db import models
from django.views.generic import TemplateView

from apps.facilitator.mixins import FacilitatorPermissionMixin
from apps.simulations.models import SimulationSession, Team
from apps.rounds.models import SessionRound, TeamRound, TeamStepProgress
from apps.audit.models import AuditLogEntry, FacilitatorAction, DomainEvent
from apps.scoring.models import FitScoreResult
from apps.decisions.models import RoundSubmission
from apps.finance.models import InitialCapitalAllocation


class DashboardView(FacilitatorPermissionMixin, TemplateView):
    template_name = 'facilitator/dashboard.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        sessions = SimulationSession.objects.all().order_by('-created_at')
        active = sessions.filter(status='RUNNING').count()
        total_sessions = sessions.count()
        total_teams = Team.objects.filter(session__in=sessions).count()
        active_teams = Team.objects.filter(session__in=sessions.filter(status='RUNNING')).count()
        recent_submissions = RoundSubmission.objects.select_related(
            'team_round__team', 'submitted_by'
        ).order_by('-submitted_at')[:10]
        recent_events = DomainEvent.objects.order_by('-occurred_at')[:10]
        ctx.update({
            'active_sessions': active,
            'total_sessions': total_sessions,
            'total_teams': total_teams,
            'active_teams': active_teams,
            'recent_submissions': recent_submissions,
            'recent_events': recent_events,
            'sessions': sessions[:5],
        })
        return ctx


class SimulationListView(FacilitatorPermissionMixin, TemplateView):
    template_name = 'facilitator/simulation_list.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        sessions = SimulationSession.objects.all().order_by('-created_at')
        session_data = []
        for s in sessions:
            teams = Team.objects.filter(session=s).count()
            rounds = SessionRound.objects.filter(session=s).count()
            session_data.append({
                'id': s.id,
                'title': s.title,
                'status': s.status,
                'status_display': s.get_status_display(),
                'join_code': s.join_code,
                'facilitator': s.facilitator.display_name if s.facilitator else '-',
                'teams': teams,
                'rounds': rounds,
                'created_at': s.created_at,
            })
        ctx['sessions'] = session_data
        return ctx


class SimulationSetupView(FacilitatorPermissionMixin, TemplateView):
    template_name = 'facilitator/simulation_setup.html'


class TeamManagementView(FacilitatorPermissionMixin, TemplateView):
    template_name = 'facilitator/team_management.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        teams = Team.objects.select_related('session', 'company_profile').all().order_by('session', 'display_label')
        team_data = []
        for t in teams:
            team_round = TeamRound.objects.filter(team=t).select_related('session_round__round_definition').first()
            profile = t.company_profile
            team_data.append({
                'id': t.id,
                'label': t.display_label,
                'session': t.session.title,
                'status': t.status,
                'status_display': t.get_status_display(),
                'company_name': profile.company_name if profile else '-',
                'target_segment': profile.get_target_segment_display() if profile and profile.target_segment else '-',
                'round': f'Round {team_round.session_round.round_definition.ordinal}' if team_round and team_round.session_round else '-',
                'progress': team_round.completion_percentage if team_round else 0,
                'submitted': team_round.state == 'SUBMITTED' if team_round else False,
            })
        ctx['teams'] = team_data
        return ctx


class RoundControlView(FacilitatorPermissionMixin, TemplateView):
    template_name = 'facilitator/round_control.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        sessions = SimulationSession.objects.all()
        session_rounds = []
        for s in sessions:
            rounds = SessionRound.objects.filter(session=s).select_related('round_definition')
            for sr in rounds:
                open_teams = TeamRound.objects.filter(session_round=sr, state='IN_PROGRESS').count()
                submitted_teams = TeamRound.objects.filter(session_round=sr, state='SUBMITTED').count()
                total_teams = TeamRound.objects.filter(session_round=sr).count()
                session_rounds.append({
                    'id': sr.id,
                    'session': s.title,
                    'round': f'Round {sr.round_definition.ordinal}',
                    'title': sr.round_definition.title,
                    'status': sr.status,
                    'status_display': sr.get_status_display(),
                    'open_teams': open_teams,
                    'submitted_teams': submitted_teams,
                    'total_teams': total_teams,
                })
        ctx['session_rounds'] = session_rounds
        return ctx


class RoundConfigurationView(FacilitatorPermissionMixin, TemplateView):
    template_name = 'facilitator/round_configuration.html'


class ResultReviewView(FacilitatorPermissionMixin, TemplateView):
    template_name = 'facilitator/result_review.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        submissions = RoundSubmission.objects.select_related(
            'team_round__team', 'team_round__session_round__round_definition',
            'submitted_by'
        ).order_by('-submitted_at')[:20]

        sub_data = []
        calc_results = FitScoreResult.objects.select_related(
            'calculation_run__submission',
            'segment'
        ).values('calculation_run__submission_id').annotate(
            max_score=models.Max('display_score')
        )
        score_map = {r['calculation_run__submission_id']: float(r['max_score']) for r in calc_results}

        for sub in submissions:
            sub_data.append({
                'team': sub.team_round.team.display_label,
                'round': f'Round {sub.team_round.session_round.round_definition.ordinal}',
                'revision': sub.revision,
                'status': sub.status,
                'status_display': sub.get_status_display(),
                'submitted_by': sub.submitted_by.display_name if sub.submitted_by else '-',
                'submitted_at': sub.submitted_at,
                'best_fit': score_map.get(sub.id, None),
            })
        ctx['submissions'] = sub_data
        return ctx


class AuditLogView(FacilitatorPermissionMixin, TemplateView):
    template_name = 'facilitator/audit_log.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        events = DomainEvent.objects.order_by('-occurred_at')[:50]
        audit_entries = AuditLogEntry.objects.order_by('-occurred_at')[:50]
        facilitator_actions = FacilitatorAction.objects.select_related('session_round', 'performed_by').order_by('-created_at')[:20]
        ctx.update({
            'events': events,
            'audit_entries': audit_entries,
            'facilitator_actions': facilitator_actions,
        })
        return ctx
