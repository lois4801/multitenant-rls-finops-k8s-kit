"""FinOps per-session and per-tenant cost metering engine with deterministic budget kill-switch."""

from __future__ import annotations

from .schemas import BudgetPolicy, FinOpsDecision, SpendAction, UsageEvent


class FinOpsMeteringEngine:
    def __init__(self) -> None:
        self._policies: dict[str, BudgetPolicy] = {}
        self._tenant_spend: dict[str, float] = {}
        self._session_spend: dict[tuple[str, str], float] = {}
        self._killed_tenants: set[str] = set()

    def register_policy(self, policy: BudgetPolicy) -> None:
        self._policies[policy.tenant_id] = policy

    def reset_kill_switch(self, tenant_id: str) -> None:
        self._killed_tenants.discard(tenant_id)

    def meter_usage(self, event: UsageEvent) -> FinOpsDecision:
        policy = self._policies.get(event.tenant_id)
        if policy is None:
            raise KeyError(f"No BudgetPolicy registered for tenant {event.tenant_id!r}")

        if event.tenant_id in self._killed_tenants:
            t_spend = self._tenant_spend.get(event.tenant_id, 0.0)
            s_spend = self._session_spend.get((event.tenant_id, event.session_id), 0.0)
            return FinOpsDecision(
                tenant_id=event.tenant_id,
                session_id=event.session_id,
                action=SpendAction.KILL_SWITCH_BLOCK,
                tenant_spend_usd=t_spend,
                session_spend_usd=s_spend,
                kill_switch_engaged=True,
                reason="Tenant kill-switch already engaged; request blocked.",
            )

        new_tenant_spend = self._tenant_spend.get(event.tenant_id, 0.0) + max(0.0, event.cost_usd)
        new_session_spend = self._session_spend.get((event.tenant_id, event.session_id), 0.0) + max(0.0, event.cost_usd)

        if new_tenant_spend > policy.monthly_limit_usd:
            self._killed_tenants.add(event.tenant_id)
            return FinOpsDecision(
                tenant_id=event.tenant_id,
                session_id=event.session_id,
                action=SpendAction.KILL_SWITCH_BLOCK,
                tenant_spend_usd=new_tenant_spend,
                session_spend_usd=new_session_spend,
                kill_switch_engaged=True,
                reason=f"Monthly tenant cap exceeded ({new_tenant_spend:.4f} > {policy.monthly_limit_usd:.2f} USD).",
            )

        if new_session_spend > policy.session_limit_usd:
            return FinOpsDecision(
                tenant_id=event.tenant_id,
                session_id=event.session_id,
                action=SpendAction.KILL_SWITCH_BLOCK,
                tenant_spend_usd=self._tenant_spend.get(event.tenant_id, 0.0),
                session_spend_usd=new_session_spend,
                kill_switch_engaged=False,
                reason=f"Per-session spend cap exceeded ({new_session_spend:.4f} > {policy.session_limit_usd:.2f} USD).",
            )

        self._tenant_spend[event.tenant_id] = new_tenant_spend
        self._session_spend[(event.tenant_id, event.session_id)] = new_session_spend

        warn_tenant = new_tenant_spend >= (policy.monthly_limit_usd * policy.warn_ratio)
        warn_session = new_session_spend >= (policy.session_limit_usd * policy.warn_ratio)
        if warn_tenant or warn_session:
            return FinOpsDecision(
                tenant_id=event.tenant_id,
                session_id=event.session_id,
                action=SpendAction.WARN,
                tenant_spend_usd=new_tenant_spend,
                session_spend_usd=new_session_spend,
                kill_switch_engaged=False,
                reason="Approaching budget threshold (>= warn_ratio).",
            )

        return FinOpsDecision(
            tenant_id=event.tenant_id,
            session_id=event.session_id,
            action=SpendAction.ALLOW,
            tenant_spend_usd=new_tenant_spend,
            session_spend_usd=new_session_spend,
            kill_switch_engaged=False,
            reason="Within tenant and session budget caps.",
        )
