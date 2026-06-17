create extension if not exists pgcrypto;

create table if not exists transactions (
    transaction_id text primary key,
    customer_id text not null,
    account_id text not null,
    amount numeric(14,2) not null,
    currency text not null,
    merchant_id text not null,
    merchant_name text not null,
    merchant_category text not null,
    shop_address text,
    city text not null,
    state text not null,
    country text not null,
    pincode text not null,
    latitude double precision,
    longitude double precision,
    device_id text,
    ip_address text not null,
    channel text not null,
    transaction_time timestamptz not null,
    created_at timestamptz not null default now()
);

create table if not exists transaction_decisions (
    decision_id uuid primary key default gen_random_uuid(),
    transaction_id text references transactions(transaction_id),
    decision text not null,
    risk_score numeric(6,4) not null,
    risk_band text not null,
    reason_codes jsonb not null,
    model_version text not null,
    rule_version text not null,
    latency_ms integer not null,
    correlation_id text not null,
    decision_time timestamptz not null,
    created_at timestamptz not null default now()
);

create table if not exists transaction_audit_log (
    audit_id uuid primary key default gen_random_uuid(),
    transaction_id text not null,
    event_type text not null,
    event_payload jsonb not null,
    created_at timestamptz not null default now()
);

create table if not exists model_predictions (
    prediction_id uuid primary key default gen_random_uuid(),
    transaction_id text references transactions(transaction_id),
    model_name text not null,
    model_version text not null,
    feature_vector jsonb not null,
    risk_score numeric(6,4) not null,
    scoring_latency_ms integer not null,
    created_at timestamptz not null default now()
);

create index if not exists idx_transactions_customer_id on transactions(customer_id);
create index if not exists idx_decisions_correlation_id on transaction_decisions(correlation_id);
create index if not exists idx_audit_transaction_id on transaction_audit_log(transaction_id);
