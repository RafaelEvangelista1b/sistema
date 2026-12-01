import { createClient } from 'https://esm.sh/@supabase/supabase-js@2'

const cors = { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': 'authorization, x-client-info, apikey, content-type', 'Access-Control-Allow-Methods': 'POST, OPTIONS' }
const json = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status, headers: { ...cors, 'Content-Type': 'application/json' } })
function bytesToB64(bytes: Uint8Array) { return btoa(String.fromCharCode(...bytes)) }
function normalizeCpf(cpf: string) { return cpf.replace(/\D/g, '') }
function validCpf(cpf: string) { const s = normalizeCpf(cpf); if (!/^\d{11}$/.test(s) || /^([0-9])\1+$/.test(s)) return false; const digit = (len: number) => { const sum = s.slice(0, len).split('').reduce((a, n, i) => a + Number(n) * (len + 1 - i), 0); const d = (sum * 10) % 11; return (d === 10 ? 0 : d) === Number(s[len]) }; return digit(9) && digit(10) }
Deno.serve(async req => {
  if (req.method === 'OPTIONS') return new Response('ok', { headers: cors })
  if (req.method !== 'POST') return json({ error: 'Método não permitido.' }, 405)
  const url = Deno.env.get('SUPABASE_URL')!, anon = Deno.env.get('SUPABASE_ANON_KEY')!, service = Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!
  const auth = req.headers.get('Authorization'); if (!auth) return json({ error: 'Não autenticado.' }, 401)
  const userClient = createClient(url, anon, { global: { headers: { Authorization: auth } } }); const { data: { user } } = await userClient.auth.getUser()
  if (!user) return json({ error: 'Sessão inválida.' }, 401)
  const admin = createClient(url, service); const { data: profile } = await admin.from('profiles').select('id').eq('id', user.id).maybeSingle()
  if (!profile) return json({ error: 'Usuário sem acesso autorizado à clínica.' }, 403)
  const keyString = Deno.env.get('CPF_ENCRYPTION_KEY'); const hmacString = Deno.env.get('CPF_LOOKUP_KEY')
  if (!keyString || !hmacString) return json({ error: 'Configure os segredos CPF_ENCRYPTION_KEY e CPF_LOOKUP_KEY.' }, 500)
  try {
    const body = await req.json(); const action = String(body.action || ''); const key = await crypto.subtle.importKey('raw', Uint8Array.from(atob(keyString), c => c.charCodeAt(0)), 'AES-GCM', false, ['encrypt', 'decrypt'])
    if (action === 'get-cpf') {
      const { data, error } = await admin.from('tutores').select('cpf_encrypted').eq('id', body.id).single()
      if (error) throw error
      if (!data.cpf_encrypted) return json({ error: 'Este tutor não possui CPF cadastrado.' }, 404)
      const [ivText, cipherText] = data.cpf_encrypted.split('.')
      const clear = await crypto.subtle.decrypt({ name: 'AES-GCM', iv: Uint8Array.from(atob(ivText), c => c.charCodeAt(0)) }, key, Uint8Array.from(atob(cipherText), c => c.charCodeAt(0)))
      return json({ cpf: new TextDecoder().decode(clear) })
    }
    if (action === 'create' || action === 'update') {
      const tutor = body.tutor || {}; const cpf = normalizeCpf(String(body.cpf || ''))
      if (action === 'update' && !cpf) {
        const { data, error } = await admin.from('tutores').update(tutor).eq('id', body.id).select().single()
        if (error) throw error; return json({ tutor: data })
      }
      if (!validCpf(cpf)) return json({ error: 'Informe um CPF válido.' }, 400)
      const hmacKey = await crypto.subtle.importKey('raw', Uint8Array.from(atob(hmacString), c => c.charCodeAt(0)), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign'])
      const hash = bytesToB64(new Uint8Array(await crypto.subtle.sign('HMAC', hmacKey, new TextEncoder().encode(cpf))))
      const { data: duplicate } = await admin.from('tutores').select('id').eq('cpf_lookup_hash', hash).maybeSingle()
      if (duplicate && duplicate.id !== body.id) return json({ error: 'Este CPF já está cadastrado.' }, 409)
      const iv = crypto.getRandomValues(new Uint8Array(12)); const ciphertext = await crypto.subtle.encrypt({ name: 'AES-GCM', iv }, key, new TextEncoder().encode(cpf))
      const payload = { ...tutor, cpf_encrypted: `${bytesToB64(iv)}.${bytesToB64(new Uint8Array(ciphertext))}`, cpf_lookup_hash: hash }
      const result = action === 'create' ? await admin.from('tutores').insert(payload).select().single() : await admin.from('tutores').update(payload).eq('id', body.id).select().single()
      if (result.error) throw result.error; return json({ tutor: result.data })
    }
    if (action === 'delete') { const { error } = await admin.from('tutores').delete().eq('id', body.id); if (error) throw error; return json({ ok: true }) }
    if (action === 'search') { const cpf = normalizeCpf(String(body.cpf || '')); if (!validCpf(cpf)) return json({ error: 'Informe um CPF válido.' }, 400); const hmacKey = await crypto.subtle.importKey('raw', Uint8Array.from(atob(hmacString), c => c.charCodeAt(0)), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']); const hash = bytesToB64(new Uint8Array(await crypto.subtle.sign('HMAC', hmacKey, new TextEncoder().encode(cpf)))); const { data, error } = await admin.from('tutores').select('id,nome,telefone,email,endereco,created_at').eq('cpf_lookup_hash', hash); if (error) throw error; return json({ tutors: data }) }
    return json({ error: 'Ação inválida.' }, 400)
  } catch (error) { return json({ error: error instanceof Error ? error.message : 'Erro ao processar CPF.' }, 500) }
})
