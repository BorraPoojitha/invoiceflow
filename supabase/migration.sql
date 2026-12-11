create extension if not exists pgcrypto;

create table if not exists public.profiles (
  id uuid primary key references auth.users(id) on delete cascade,
  email text not null,
  full_name text,
  created_at timestamptz not null default now()
);

create table if not exists public.business_profiles (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  business_name text not null default 'My Business',
  address text,
  email text,
  phone text,
  tax_id text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.clients (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  name text not null,
  email text,
  address text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.invoices (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  client_id uuid references public.clients(id) on delete set null,
  invoice_number text not null,
  issue_date date not null,
  due_date date not null,
  currency text not null default 'INR',
  status text not null check (status in ('Draft','Unpaid','Paid','Overdue')) default 'Draft',
  tax_percent numeric(7,3) not null default 0,
  discount_amount numeric(14,2) not null default 0,
  subtotal numeric(14,2) not null default 0,
  tax_amount numeric(14,2) not null default 0,
  total_amount numeric(14,2) not null default 0,
  notes text,
  payment_instructions text,
  public_token text unique,
  published_at timestamptz,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique(user_id, invoice_number)
);

create table if not exists public.invoice_line_items (
  id uuid primary key default gen_random_uuid(),
  invoice_id uuid not null references public.invoices(id) on delete cascade,
  description text not null,
  quantity numeric(12,3) not null default 1,
  unit_price numeric(14,2) not null,
  line_total numeric(14,2) not null,
  sort_order integer not null default 0
);

alter table public.profiles enable row level security;
alter table public.business_profiles enable row level security;
alter table public.clients enable row level security;
alter table public.invoices enable row level security;
alter table public.invoice_line_items enable row level security;

drop policy if exists "profiles own data" on public.profiles;
drop policy if exists "business own data" on public.business_profiles;
drop policy if exists "clients own data" on public.clients;
drop policy if exists "invoices own data" on public.invoices;
drop policy if exists "invoice items via owner" on public.invoice_line_items;
drop policy if exists "published invoice public read" on public.invoices;
drop policy if exists "published invoice items public read" on public.invoice_line_items;

create policy "profiles own data" on public.profiles for all using (auth.uid()=id) with check (auth.uid()=id);
create policy "business own data" on public.business_profiles for all using (auth.uid()=user_id) with check (auth.uid()=user_id);
create policy "clients own data" on public.clients for all using (auth.uid()=user_id) with check (auth.uid()=user_id);
create policy "invoices own data" on public.invoices for all using (auth.uid()=user_id) with check (auth.uid()=user_id);
create policy "invoice items via owner" on public.invoice_line_items for all using (
  exists (select 1 from public.invoices i where i.id=invoice_id and i.user_id=auth.uid())
) with check (
  exists (select 1 from public.invoices i where i.id=invoice_id and i.user_id=auth.uid())
);

create policy "published invoice public read" on public.invoices for select using (status <> 'Draft' and public_token is not null);
create policy "published invoice items public read" on public.invoice_line_items for select using (
  exists (
    select 1 from public.invoices i
    where i.id=invoice_id and i.status <> 'Draft' and i.public_token is not null
  )
);

create or replace function public.handle_new_user() returns trigger language plpgsql security definer set search_path=public as $$
begin
  insert into public.profiles(id,email,full_name) values (new.id,new.email,coalesce(new.raw_user_meta_data->>'full_name',''));
  insert into public.business_profiles(user_id,business_name,email) values (new.id,coalesce(new.raw_user_meta_data->>'business_name','My Business'),new.email);
  return new;
end; $$;

drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created after insert on auth.users for each row execute procedure public.handle_new_user();

notify pgrst, 'reload schema';

grant usage on schema public to anon, authenticated, service_role;
grant all privileges on all tables in schema public to service_role;
grant select on public.profiles, public.business_profiles, public.clients, public.invoices, public.invoice_line_items to anon, authenticated;
grant insert, update, delete on public.profiles, public.business_profiles, public.clients, public.invoices, public.invoice_line_items to authenticated;
grant usage, select on all sequences in schema public to anon, authenticated, service_role;
