-- ============================================================================
-- 07 · EVENTOS DE LA WEB (14-12-2026) — lo corre Vic en el SQL Editor del Supabase del PODCAST.
-- Mide visitas, clics al buzón y consultas enviadas, con su origen (utm o sitio que la mandó).
-- Sin IP, sin navegador, sin nada que identifique a una persona.
-- Solo la clave secreta del servidor (service_role) escribe y lee: el navegador NO tiene acceso.
-- (La columna `origen` de `consultas` ya existe desde 01_consultas.sql: no hace falta tocarla.)
-- ============================================================================

create table if not exists public.eventos_web (
  id              bigint generated always as identity primary key,
  creado_en       timestamptz not null default now(),
  tipo            text not null check (tipo in ('visita', 'clic_consulta', 'consulta_enviada')),
  origen_fuente   text check (length(origen_fuente) <= 80),
  origen_medio    text check (length(origen_medio) <= 80),
  origen_campana  text check (length(origen_campana) <= 80),
  referente       text check (length(referente) <= 120),
  ruta            text check (length(ruta) <= 120),
  entorno         text check (entorno in ('web', 'local'))
);

create index if not exists eventos_web_creado_en on public.eventos_web (creado_en);

-- RLS prendido y SIN políticas: anon y authenticated no ven ni escriben nada.
alter table public.eventos_web enable row level security;

-- Desde el 30-10-2026 una tabla nueva nace sin permisos (aviso de Supabase): se le da solo al servidor.
revoke all on public.eventos_web from anon, authenticated;
grant select, insert on public.eventos_web to service_role;

comment on table public.eventos_web is 'Medición propia de la web del podcast (14-12-2026). Sin datos personales.';
