Python 3.14.0 (tags/v3.14.0:ebf955d, Oct  7 2025, 10:15:03) [MSC v.1944 64 bit (AMD64)] on win32
Enter "help" below or click "Help" above for more information.
# Escola Hub — Startec (React + Vite + Firebase + Serverless IA)

---

This single file contains the starter repository files for the **Escola Hub** MVP. Copy each file into your local project or into an online editor (Replit / GitHub) as named.

---

## FILE: package.json
```json
{
  "name": "escola-liceu n-5104 eng. joão beirão",
  "private": true,
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "firebase": "^10.16.0",
    "react": "^18.2.0",
    "react-dom": "^18.2.0"
  },
  "devDependencies": {
    "vite": "^5.0.0"
  }
}
```

---

## FILE: .gitignore
```
node_modules
dist
.env
serviceAccountKey.json
```

---

## FILE: vite.config.js
```javascript
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
})
```

---

## FILE: public/manifest.json
```json
{
  "short_name": "EscolaHub",
  "name": "Escola liceu n-5104 eng. joão beirão - Painel Escolar",
  "startec-jb_url": ".",
  "display": "standalone",
  "background_color": "#ffffff",
  "description": "Portal e assistente IA para gestão escolar",
  "icons": [
    {
      "src": "/icon-192.png",
      "sizes": "192x192",
      "type": "image/png"
    },
    {
      "src": "/icon-512.png",
      "sizes": "512x512",
      "type": "image/png"
    }
  ]
}
```

---

## FILE: public/service-worker.js
```javascript
self.addEventListener('install', function(event) {
  self.skipWaiting();
});

self.addEventListener('fetch', function(event) {
  // Simple network-first strategy for demo
  event.respondWith(
    fetch(event.request).catch(() => caches.match(event.request))
  );
});
```

---

## FILE: src/main.jsx
```jsx
import React from 'react'
import { createRoot } from 'react-dom/client'
import App from './App'
import './index.css'

createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
)
```

---

## FILE: src/index.css
```css
body { font-family: system-ui, Arial, sans-serif; margin:0; padding:0; }
.container { max-width:1000px; margin:20px auto; padding:10px; }
button { padding:8px 12px; border-radius:6px; }
textarea { width:100%; }
```

---

## FILE: src/App.jsx
```jsx
import React from 'react'
import Login from './pages/Login'
import AdminPanel from './pages/AdminPanel'

// Simple routing by hash - replace with React Router later
export default function App(){
  const hash = window.location.hash.replace('#','') || 'login'
  return (
    <div className="container">
      {hash === 'login' && <Login />}
      {hash === 'admin' && <AdminPanel />}
      {hash === 'home' && <div><h2>Bem-vindo ao Escola liceu n-5104 eng. joão beirão </h2></div>}
    </div>
  )
}
```

---

## FILE: src/firebaseConfig.js (TEMPLATE - replace with your Firebase values)
```javascript
// src/firebaseConfig.js
import { initializeApp } from 'firebase/app';
import { getAuth } from 'firebase/auth';
import { getFirestore } from 'firebase/firestore';

const firebaseConfig = {
  apiKey: "REPLACE_WITH_YOUR_APIKEY",
  authDomain: "YOUR_PROJECT.firebaseapp.com",
  projectId: "YOUR_PROJECT_ID",
  storageBucket: "YOUR_PROJECT.appspot.com",
  messagingSenderId: "SENDER_ID",
  appId: "APP_ID"
};

const app = initializeApp(firebaseConfig);
export const auth = getAuth(app);
export const db = getFirestore(app);
export default app;
```

---

## FILE: src/pages/Login.jsx
```jsx
import React, { useState } from 'react'
import { auth } from '../firebaseConfig'
import { signInWithEmailAndPassword } from 'firebase/auth'

export default function Login(){
  const [email, setEmail] = useState('')
  const [pwd, setPwd] = useState('')
  const [err, setErr] = useState('')

  const handleLogin = async () => {
    try{
      await signInWithEmailAndPassword(auth,email,pwd)
      // redirect to admin panel (if admin)
      window.location.hash = 'admin'
      window.location.reload()
    }catch(e){
      setErr(e.message)
    }
  }

  return (
    <div>
      <h2>Login — Escola liceu n-5104 eng. joão beirão </h2>
      <input placeholder="email" value={email} onChange={e=>setEmail(e.target.value)} />
      <br/>
      <input placeholder="senha" type="password" value={pwd} onChange={e=>setPwd(e.target.value)} />
      <br/>
      <button onClick={handleLogin}>Entrar</button>
      {err && <p style={{color:'red'}}>{err}</p>}
    </div>
  )
}
```

---

## FILE: src/pages/AdminPanel.jsx
```jsx
import React, { useState, useEffect } from 'react'
import { getAuth } from 'firebase/auth'

export default function AdminPanel(){
  const [prompt, setPrompt] = useState('')
  const [resp, setResp] = useState('')
  const [loading, setLoading] = useState(false)
  const [isAdmin, setIsAdmin] = useState(false)

  useEffect(()=>{
    const auth = getAuth()
    auth.onAuthStateChanged(async user => {
      if(!user) { window.location.hash='login'; window.location.reload(); return }
      const token = await user.getIdTokenResult(true)
      if(token && token.claims && token.claims.admin) setIsAdmin(true)
      else {
        // fallback: not admin => redirect to home
        alert('Acesso restrito: apenas membros da direção');
        window.location.hash='home'; window.location.reload();
      }
    })
  },[])

  const handleAsk = async () => {
    if(!prompt.trim()) return alert('Escreve a pergunta')
    setLoading(true)
    try{
      const r = await fetch('/api/ia',{
        method:'POST', headers:{'Content-Type':'application/json'},
        body: JSON.stringify({ prompt, context: 'Você é assistente administrativo escolar. Responda de forma objetiva e prática.' })
      })
      const j = await r.json()
      if(j.error) setResp('Erro: '+JSON.stringify(j))
      else setResp(j.result)
    }catch(e){ setResp('Erro: '+e.message) }
    finally{ setLoading(false) }
  }

  return (
    <div>
      <h2>Painel da Direção — Assistente IA</h2>
      <textarea rows={6} value={prompt} onChange={e=>setPrompt(e.target.value)} placeholder="Ex.: Gera relatório de faltas da sala 13 no periodo da tarde nos últimos 30 dias"></textarea>
      <br/>
      <button onClick={handleAsk} disabled={loading}>{loading ? 'A processar...' : 'Enviar à IA'}</button>

      <h3>Resposta</h3>
      <pre style={{whiteSpace:'pre-wrap'}}>{resp}</pre>
    </div>
  )
}
```

---

## FILE: api/ia.js  (Serverless function for Vercel)
```javascript
import fetch from 'node-fetch'

export default async function handler(req,res){
  if(req.method !== 'POST') return res.status(405).json({error:'Method not allowed'})
  try{
    const { prompt, context = '' } = req.body
    if(!prompt) return res.status(400).json({error:'Missing prompt'})
... 
...     const HF_TOKEN = process.env.HF_TOKEN
...     const MODEL = process.env.HF_MODEL || 'google/flan-t5-small'
... 
...     const payload = { inputs: `${context}\n\n${prompt}`, parameters: { max_new_tokens: 512 } }
... 
...     const resp = await fetch(`https://api-inference.huggingface.co/models/${MODEL}`,{
...       method:'POST',
...       headers:{ 'Authorization': `Bearer ${HF_TOKEN}`, 'Content-Type':'application/json' },
...       body: JSON.stringify(payload)
...     })
... 
...     if(!resp.ok){
...       const text = await resp.text()
...       return res.status(500).json({ error:'HF error', details: text })
...     }
... 
...     const data = await resp.json()
...     const resultText = Array.isArray(data) ? (data[0].generated_text || JSON.stringify(data)) : (data.generated_text || JSON.stringify(data))
...     return res.status(200).json({ result: resultText })
...   }catch(err){
...     console.error(err)
...     return res.status(500).json({ error:'Server error', details: err.message })
...   }
... }
... ```
... 
... ---
... 
... ## FILE: README.md (deploy & setup instructions)
... ```markdown
... # Escola liceu n-5104 eng. joão beirão — Startec jb
... 
... Este repositório contém um MVP para a IA administrativa da escola: frontend React (Vite) + serverless function `/api/ia` (Vercel) + Firebase (Auth + Firestore).
... 
... ## Passos rápidos para publicar (100% grátis)
... 
... 1. **Criar repositório GitHub** e dar push do código.
... 2. **Firebase**
...    - Cria um projeto em https://console.firebase.google.com
...    - Ativa Authentication -> Email/Password
...    - Cria Cloud Firestore (modo de teste para iniciar)
   - (Opcional) baixa Service Account JSON se quiser usar o script `setAdmin.js` local para custom claims
3. **Hugging Face**
   - Cria conta em https://huggingface.co
   - Vai a Settings -> Access Tokens -> Create new token
   - Guarda o token (HF_TOKEN)
4. **Vercel**
   - Cria conta em https://vercel.com e importa o repositório GitHub
   - Em Settings -> Environment Variables, adiciona:
     - `HF_TOKEN` = <teu token>
     - `HF_MODEL` = opcional (ex.: google/flan-t5-small)
   - Deploy automático após import
5. **Firebase Admin (custom claims)**
   - Para marcar um user como admin, corre localmente um script Node.js com as credenciais serviceAccountKey.json e o UID do utilizador. (Há exemplo no guia do Firebase)
6. **Testar PWA**
   - Depois do deploy, abre o site no Chrome Android e usa "Adicionar à tela inicial" para instalar.

## Notas de segurança
- Não pongas tokens no frontend.
- Usa Firestore Rules para proteger dados.
- Limita o uso da IA apenas a membros com claim admin.
```

---

## OPTIONAL: setAdmin.js (script local para setar custom claim admin)
```javascript
// setAdmin.js
const admin = require('firebase-admin');
const serviceAccount = require('./serviceAccountKey.json');

admin.initializeApp({ credential: admin.credential.cert(serviceAccount) });

const uid = process.argv[2];
if(!uid) { console.log('Usage: node setAdmin.js <UID>'); process.exit(1) }

admin.auth().setCustomUserClaims(uid, { admin: true })
  .then(()=> console.log('Claim set to admin for', uid))
  .catch(console.error)
```

---
