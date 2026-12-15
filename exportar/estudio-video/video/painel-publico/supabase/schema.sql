-- Banco do Estúdio de Vídeo (Supabase/Postgres). Rode uma vez no SQL Editor do projeto novo.
-- Tudo passa pela função "estudio-video" (service role): as tabelas ficam com RLS ligado e sem política (ninguém lê direto).
create extension if not exists pgcrypto with schema extensions;

create table estudio_usuarios (
  id uuid primary key default gen_random_uuid(),
  login text unique not null, nome text not null, senha_hash text not null,
  admin boolean default false, aprovado boolean default true, criado_em timestamptz default now());

create table estudio_tentativas (id bigserial primary key, ok boolean, login text, criado_em timestamptz default now());

create table estudio_referencias (
  id uuid primary key default gen_random_uuid(),
  nome text, link text, notas text, tags text[] default '{}', capa text, criado_em timestamptz default now());

create table estudio_pedidos (
  id uuid primary key default gen_random_uuid(),
  titulo text, briefing text, roteiro text,
  bruto jsonb default '[]', apoio jsonb default '[]', referencias uuid[] default '{}',
  formato text default '9:16', com_legenda boolean default true, sem_legenda boolean default false,
  mosca text default 'marca', mosca_arquivo jsonb, vinheta boolean default false,
  tarja jsonb,                 -- preenchido = edição rápida (montada no editor do painel)
  status text default 'enviado', notas text, entregas jsonb default '[]', ajustes jsonb default '[]',
  projeto jsonb,               -- {branch, pasta} do projeto, para ajustes
  sessao_url text, worker_token text default encode(gen_random_bytes(24), 'hex'),
  dono uuid references estudio_usuarios(id), arquivado boolean default false,
  criado_em timestamptz default now(), atualizado_em timestamptz default now());

create table estudio_licoes (id uuid primary key default gen_random_uuid(), texto text, pedido uuid, titulo text, criado_em timestamptz default now());

create table estudio_previas (
  id uuid primary key default gen_random_uuid(), url text, dono uuid, status text default 'baixando',
  path text, erro text, worker_token text default encode(gen_random_bytes(24), 'hex'), criado_em timestamptz default now());

create table estudio_push_subs (endpoint text primary key, p256dh text, auth text, usuario uuid, criado_em timestamptz default now());

alter table estudio_usuarios enable row level security;
alter table estudio_tentativas enable row level security;
alter table estudio_referencias enable row level security;
alter table estudio_pedidos enable row level security;
alter table estudio_licoes enable row level security;
alter table estudio_previas enable row level security;
alter table estudio_push_subs enable row level security;

-- Bucket privado dos vídeos (limite 50 MB por arquivo: entregas saem em até 45 MB)
insert into storage.buckets (id, name, public, file_size_limit) values ('estudio-video', 'estudio-video', false, 52428800)
on conflict (id) do nothing;

create or replace function estudio_login(p_login text, p_senha text)
returns table(id uuid, nome text, admin boolean) language plpgsql security definer set search_path = public as $$
declare u estudio_usuarios;
begin
  p_login := lower(trim(coalesce(p_login, '')));
  if (select count(*) from estudio_tentativas t where not t.ok and t.login = p_login and t.criado_em > now() - interval '15 minutes') >= 10
     or (select count(*) from estudio_tentativas t where not t.ok and t.criado_em > now() - interval '15 minutes') >= 60 then
    raise exception 'Muitas tentativas com senha errada. Tente de novo em 15 minutos.';
  end if;
  select * into u from estudio_usuarios g where g.login = p_login;
  if u.id is null or p_senha is null or extensions.crypt(p_senha, u.senha_hash) <> u.senha_hash then
    insert into estudio_tentativas(ok, login) values (false, p_login); return;
  end if;
  if not u.aprovado then raise exception 'Seu acesso está aguardando a liberação do administrador.'; end if;
  return query select u.id, u.nome, u.admin;
end $$;

create or replace function estudio_criar_usuario(p_login text, p_nome text, p_senha text, p_aprovado boolean)
returns uuid language plpgsql security definer set search_path = public as $$
declare v uuid; l text := lower(trim(coalesce(p_login, '')));
begin
  if not p_aprovado and (select count(*) from estudio_usuarios where not aprovado) >= 20 then raise exception 'Muitos cadastros esperando liberação. Fale com o administrador.'; end if;
  if trim(coalesce(p_nome, '')) = '' then raise exception 'Escreva o nome.'; end if;
  if l !~ '^[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}$' or char_length(l) > 120 then raise exception 'E-mail inválido.'; end if;
  if p_senha is null or char_length(p_senha) < 8 then raise exception 'A senha precisa ter pelo menos 8 caracteres.'; end if;
  if exists (select 1 from estudio_usuarios where login = l) then raise exception 'Esse e-mail já tem acesso.'; end if;
  insert into estudio_usuarios (login, nome, senha_hash, aprovado) values (l, left(trim(p_nome), 80), extensions.crypt(p_senha, extensions.gen_salt('bf')), p_aprovado) returning id into v;
  return v;
end $$;

create or replace function estudio_definir_senha(p_id uuid, p_nova text)
returns void language plpgsql security definer set search_path = public as $$
begin
  if p_nova is null or char_length(p_nova) < 8 then raise exception 'A senha precisa ter pelo menos 8 caracteres.'; end if;
  update estudio_usuarios set senha_hash = extensions.crypt(p_nova, extensions.gen_salt('bf')) where id = p_id;
end $$;

-- Arquivos sem pedido ativo (pedido arquivado ou envio abandonado): a função apaga pela API do Storage
create or replace function estudio_orfaos(horas integer default 24)
returns setof text language sql stable security definer set search_path = public, storage as $$
  select o.name from storage.objects o
  where o.bucket_id = 'estudio-video' and split_part(o.name, '/', 1) in ('uploads', 'entregas')
    and o.created_at < now() - make_interval(hours => horas)
    and not exists (select 1 from estudio_pedidos p where not p.arquivado and p::text like '%' || split_part(o.name, '/', 2) || '%')
    and not exists (select 1 from estudio_referencias r where r::text like '%' || split_part(o.name, '/', 2) || '%')
  limit 1000
$$;

create or replace function estudio_uso() returns bigint language sql stable security definer set search_path = public, storage as $$
  select coalesce(sum((metadata->>'size')::bigint), 0) from storage.objects where bucket_id = 'estudio-video';
$$;

revoke all on function estudio_login, estudio_criar_usuario, estudio_definir_senha, estudio_orfaos, estudio_uso from public, anon, authenticated;

-- Primeiro administrador (troque e-mail, nome e senha):
-- select estudio_criar_usuario('voce@empresa.com', 'Seu Nome', 'senha-forte-aqui', true);
-- update estudio_usuarios set admin = true where login = 'voce@empresa.com';
