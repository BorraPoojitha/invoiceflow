-- Run once on existing projects. Safe to repeat. No invoice or token changes.
begin;
set local lock_timeout = '5s';

alter table public.invoices enable row level security;
alter table public.invoice_line_items enable row level security;

drop policy if exists "published invoice public read" on public.invoices;
drop policy if exists "published invoice items public read" on public.invoice_line_items;

-- Only the backend resolves a share token. Signed-in direct reads still use
-- the existing owner policies, including the parent check for line items.
revoke all privileges on public.invoices, public.invoice_line_items from anon, public;

-- Row policies cannot constrain table-wide truncation.
revoke truncate on public.profiles, public.business_profiles, public.clients,
    public.invoices, public.invoice_line_items from anon, authenticated, public;

do $verify$
begin
    if exists (
        select 1 from pg_class c
        where c.oid in ('public.invoices'::regclass, 'public.invoice_line_items'::regclass)
          and (not c.relrowsecurity
               or has_table_privilege('anon', c.oid, 'SELECT,INSERT,UPDATE,DELETE,TRUNCATE')
               or not has_table_privilege('authenticated', c.oid, 'SELECT')
               or not has_table_privilege('service_role', c.oid, 'SELECT')
               or (select count(*) from pg_policy p where p.polrelid = c.oid) <> 1
               or not exists (
                    select 1 from pg_policy p where p.polrelid = c.oid
                    and p.polname = case c.relname when 'invoices' then 'invoices own data'
                                                    else 'invoice items via owner' end
                    and p.polcmd = '*' and p.polqual is not null and p.polwithcheck is not null
               ))
    ) then
        raise exception 'Review invoice grants and owner policies before proceeding';
    end if;
    if exists (
        select 1 from pg_tables t
        where schemaname = 'public'
          and tablename in ('profiles','business_profiles','clients','invoices','invoice_line_items')
          and has_table_privilege('authenticated', format('public.%I', tablename), 'TRUNCATE')
    ) then
        raise exception 'Unexpected authenticated TRUNCATE grant';
    end if;
end
$verify$;

notify pgrst, 'reload schema';
commit;
