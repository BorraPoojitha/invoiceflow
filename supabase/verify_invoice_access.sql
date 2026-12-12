-- Read-only verification for the SQL editor. Expect two rows, both with
-- RLS enabled, no anonymous privileges and exactly one owner policy.
select c.relname as relation,
       c.relrowsecurity as rls_enabled,
       has_table_privilege('anon', c.oid, 'SELECT,INSERT,UPDATE,DELETE,TRUNCATE') as anonymous_access,
       has_table_privilege('authenticated', c.oid, 'SELECT') as owner_select,
       has_table_privilege('authenticated', c.oid, 'TRUNCATE') as authenticated_truncate,
       has_table_privilege('service_role', c.oid, 'SELECT') as backend_select,
       array(select p.polname from pg_policy p where p.polrelid = c.oid) as policies
from pg_class c
where c.oid in ('public.invoices'::regclass, 'public.invoice_line_items'::regclass)
order by c.relname;
