-- =============================================================================
-- DETRÁS DEL CARTEL — dos arreglos de seguridad encontrados en la auditoría del 28-11-2026
-- Correr en: SQL Editor → New query → pegar → Run. Es seguro correrlo más de una vez.
--
-- 1) Las notas (consulta_notas) las podía corregir o borrar alguien que YA NO está en
--    `autorizados` (si alguna vez se lo revoca), mientras pueda seguir entrando con Google.
--    Faltaba la misma comprobación que ya tienen el resto de las políticas.
-- 2) tocar_actualizado_en() no fijaba search_path: es el aviso que marca el Security Linter
--    de Supabase. Se lo fija vacío, que es lo que recomienda Postgres para funciones SECURITY
--    DEFINER/con privilegios — así no puede verse afectada por una tabla u función con el
--    mismo nombre en otro esquema.
-- =============================================================================

-- ── 1) consulta_notas: corregir/borrar exige seguir estando autorizado ──────────────────────
drop policy if exists "cada uno corrige sus notas" on public.consulta_notas;
create policy "cada uno corrige sus notas"
  on public.consulta_notas for update
  to authenticated
  using (
    lower(coalesce(autor, '')) = lower(auth.jwt() ->> 'email')
    and exists (select 1 from public.autorizados a where lower(a.email) = lower(auth.jwt() ->> 'email'))
  )
  with check (
    lower(coalesce(autor, '')) = lower(auth.jwt() ->> 'email')
    and exists (select 1 from public.autorizados a where lower(a.email) = lower(auth.jwt() ->> 'email'))
  );

drop policy if exists "cada uno borra sus notas" on public.consulta_notas;
create policy "cada uno borra sus notas"
  on public.consulta_notas for delete
  to authenticated
  using (
    lower(coalesce(autor, '')) = lower(auth.jwt() ->> 'email')
    and exists (select 1 from public.autorizados a where lower(a.email) = lower(auth.jwt() ->> 'email'))
  );

-- ── 2) search_path fijo en el trigger ────────────────────────────────────────────────────────
create or replace function public.tocar_actualizado_en()
returns trigger
language plpgsql
set search_path = ''
as $$
begin
  new.actualizado_en := now();
  if new.borrada and not old.borrada then
    new.borrada_en := now();
  elsif not new.borrada then
    new.borrada_en := null;
  end if;
  return new;
end;
$$;
