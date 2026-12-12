-- Run once in the Supabase SQL Editor on an existing AgriFlow database.
-- Adds UPI payments (farmer UPI ID + customer UTR reference).
-- Product images need no SQL: products.image_url already exists, and the backend
-- creates the "product-images" storage bucket on the first upload.

alter table profiles add column if not exists upi_id text;
alter table orders add column if not exists upi_ref text;

-- Drop the old payment checks whatever they were named, then add the new ones.
do $$
declare c record;
begin
  for c in
    select conname from pg_constraint
    where conrelid = 'public.orders'::regclass
      and contype = 'c'
      and (pg_get_constraintdef(oid) ilike '%payment_method%'
           or pg_get_constraintdef(oid) ilike '%payment_status%')
  loop
    execute format('alter table public.orders drop constraint %I', c.conname);
  end loop;
end $$;

alter table orders add constraint orders_payment_method_check
  check (payment_method in ('cod', 'online', 'upi'));
alter table orders add constraint orders_payment_status_check
  check (payment_status in ('pending', 'verifying', 'paid'));

-- Check: should list upi_id and upi_ref
select table_name, column_name from information_schema.columns
where table_schema = 'public' and column_name in ('upi_id', 'upi_ref');
