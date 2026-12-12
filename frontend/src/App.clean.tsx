import {useEffect,useMemo,useState} from 'react';import {Link,Navigate,Route,Routes,useNavigate,useParams,useSearchParams} from 'react-router-dom';import {createClient,Session} from '@supabase/supabase-js';import {toast} from 'sonner';import {LayoutDashboard,ReceiptText,Unplug,LogOut,Plus,Search,Download,Copy,Trash2,ArrowRight,Check,Menu,X,Eye,Send,Sparkles} from 'lucide-react';
const supabaseUrl=import.meta.env.VITE_SUPABASE_URL;const supabaseAnon=import.meta.env.VITE_SUPABASE_ANON_KEY;const supabase=supabaseUrl&&supabaseAnon?createClient(supabaseUrl,supabaseAnon):null;const API=import.meta.env.VITE_API_URL||'http://localhost:8000';
async function api(path:string,options:RequestInit={}){const {data:{session}}=await supabase!.auth.getSession();const r=await fetch(API+path,{...options,headers:{'Content-Type':'application/json',...(session?.access_token?{Authorization:`Bearer ${session.access_token}`}:{})}});if(!r.ok){const e=await r.json().catch(()=>({detail:'Request failed'}));throw new Error(e.detail||'Request failed')}if(r.status===204)return null;return r.json()}
function Logo({light=false}:{light?:boolean}){return <div className="flex items-center gap-2.5 text-[17px] font-bold"><div className={`grid h-8 w-8 place-items-center rounded-lg ${light?'bg-white text-slate-950':'bg-indigo-600 text-white'}`}><ReceiptText size={18}/></div><span className={light?'text-white':'text-slate-950'}>InvoiceFlow</span></div>}
function Landing(){return <div className="min-h-screen bg-white"><nav className="mx-auto flex max-w-7xl items-center justify-between px-5 py-5"><Logo/><div className="hidden gap-7 text-sm text-slate-600 md:flex"><a href="#how">How it works</a><a href="#features">Features</a><a href="#pricing">Pricing</a><Link className="text-slate-900" to="/login">Sign in</Link><Link className="rounded-lg bg-indigo-600 px-4 py-2.5 font-semibold text-white" to="/login?mode=signup">Get Started</Link></div></nav><main><section className="mx-auto max-w-6xl px-5 pb-20 pt-16 text-center"><div className="mx-auto mb-6 inline-flex items-center gap-2 rounded-full border border-indigo-100 bg-indigo-50 px-3 py-1.5 text-xs font-semibold text-indigo-700"><Sparkles size={13}/>Claude MCP · No extra AI fee</div><h1 className="text-5xl font-bold leading-tight tracking-tight text-slate-950 md:text-7xl">Turn conversations<br/><span className="text-indigo-600">into invoices.</span></h1><p className="mx-auto mt-6 max-w-2xl text-lg leading-8 text-slate-600">Describe an invoice in Claude. InvoiceFlow validates, stores, and prepares it for sharing—then keeps payments organized.</p><div className="mt-9 flex justify-center gap-3"><Link className="rounded-lg bg-indigo-600 px-6 py-3 font-semibold text-white" to="/login?mode=signup">Get Started Free <ArrowRight className="inline" size={16}/></Link><a className="rounded-lg border px-6 py-3 font-semibold" href="#how">See how it works</a></div><div className="mx-auto mt-14 max-w-4xl rounded-2xl border bg-slate-50 p-3 text-left shadow-2xl"><div className="grid gap-5 rounded-xl bg-white p-6 md:grid-cols-2"><div className="rounded-xl bg-slate-950 p-5 text-sm leading-7 text-slate-200">Create an invoice for ABC Technologies... UI design ₹10,000, frontend ₹20,000, deployment ₹5,000. Apply 18% GST.</div><div className="rounded-xl border p-5"><div className="flex justify-between"><b>INV-1001</b><span className="rounded-full bg-amber-50 px-2 py-1 text-xs text-amber-700">Draft</span></div><div className="mt-6 space-y-2 text-sm"><div className="flex justify-between"><span>Subtotal</span><b>₹35,000</b></div><div className="flex justify-between"><span>GST</span><b>₹6,300</b></div><div className="flex justify-between border-t pt-3 text-base"><span>Total</span><b>₹41,300</b></div></div></div></div></div></section><section id="how" className="border-y bg-slate-50 px-5 py-20"><div className="mx-auto max-w-6xl"><h2 className="text-center text-3xl font-bold">From prompt to paid in three steps</h2><div className="mt-10 grid gap-5 md:grid-cols-3">{[['1','Describe','Tell Claude what to invoice in natural language.'],['2','Review','Edit every detail in the professional invoice editor.'],['3','Publish','Share a secure link and track payment manually.']].map(x=><div className="rounded-xl border bg-white p-6" key={x[0]}><div className="grid h-9 w-9 place-items-center rounded-full bg-indigo-50 font-bold text-indigo-600">{x[0]}</div><h3 className="mt-5 text-lg font-bold">{x[1]}</h3><p className="mt-2 text-sm leading-6 text-slate-600">{x[2]}</p></div>)}</div></div></section><section id="features" className="mx-auto max-w-6xl px-5 py-20"><h2 className="text-3xl font-bold">Everything after the conversation</h2><div className="mt-8 grid gap-4 md:grid-cols-3">{['Deterministic calculations','Secure public links','PDF downloads','Search and filters','Real MCP tools','Supabase row-level security'].map(t=><div className="flex items-center gap-3 rounded-xl border p-5" key={t}><Check className="text-indigo-600" size={18}/><b className="text-sm">{t}</b></div>)}</div></section><section id="pricing" className="bg-slate-950 px-5 py-20 text-white"><h2 className="text-center text-3xl font-bold">Simple pricing. No AI inference bill.</h2><div className="mx-auto mt-10 grid max-w-5xl gap-5 md:grid-cols-3">{[{n:'Free',p:'₹0',f:['5 invoices/month','PDF downloads','Public links']},{n:'Pro',p:'₹499',f:['Unlimited invoices','PDF downloads','Public links','Claude MCP']},{n:'Business',p:'₹1,499',f:['Everything in Pro','Teams — future','Custom branding — future','Advanced reporting — future']}].map(x=><div className="rounded-2xl border border-white/10 bg-white/5 p-6" key={x.n}><b>{x.n}</b><p className="mt-5 text-4xl font-bold">{x.p}<span className="text-sm font-normal text-slate-400">/month</span></p><ul className="mt-6 space-y-3">{x.f.map(f=><li className="text-sm text-slate-300" key={f}>✓ {f}</li>)}</ul><Link className="mt-7 block rounded-lg bg-white px-4 py-2.5 text-center font-bold text-slate-950" to="/login?mode=signup">Get started</Link></div>)}</div></section></main></div>}
function PasswordRecovery({verified = false, address = ''}: {verified?: boolean, address?: string}) {
  const [email, setEmail] = useState(address)
  const [password, setPassword] = useState('')
  const [repeat, setRepeat] = useState('')
  const [busy, setBusy] = useState(false)
  const [sent, setSent] = useState(false)
  const [error, setError] = useState('')

  async function submit(e: React.FormEvent) {
    e.preventDefault()
    if (busy || !supabase) return
    if (verified && password !== repeat) return setError('Passwords do not match.')
    setBusy(true)
    setError('')
    try {
      if (!verified) {
        const result = await supabase.auth.resetPasswordForEmail(email.trim(), {
          redirectTo: window.location.origin + '/login'
        })
        if (result.error) throw result.error
        setSent(true)
        return
      }
      const result = await supabase.auth.updateUser({password})
      if (result.error) throw result.error
      setPassword('')
      setRepeat('')
      const logout = await supabase.auth.signOut()
      if (logout.error) {
        setError('Your password changed. Please sign out before signing in again.')
        return
      }
      window.location.replace('/login?updated=1')
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Please try again.')
    } finally {
      setBusy(false)
    }
  }

  return <div className="grid min-h-screen place-items-center bg-slate-50 p-5">
    <form onSubmit={submit} className="w-full max-w-md rounded-2xl border bg-white p-7">
      <Logo/>
      <h1 className="mt-8 text-2xl font-bold">{verified ? 'Choose a new password' : sent ? 'Check your email' : 'Reset your password'}</h1>
      {sent ? <p role="status" className="mt-4 text-sm text-slate-600">If an account exists, follow the reset link in your inbox. Check your spam folder too.</p> : verified ? <>
        <label className="mt-6 block text-sm font-semibold">New password
          <input className="mt-2 w-full rounded-lg border px-3 py-2.5" type="password" autoComplete="new-password" value={password} onChange={e=>setPassword(e.target.value)} minLength={6} required/>
        </label>
        <label className="mt-4 block text-sm font-semibold">Confirm password
          <input className="mt-2 w-full rounded-lg border px-3 py-2.5" type="password" autoComplete="new-password" value={repeat} onChange={e=>setRepeat(e.target.value)} minLength={6} required/>
        </label>
      </> : <label className="mt-6 block text-sm font-semibold">Email
        <input className="mt-2 w-full rounded-lg border px-3 py-2.5" type="email" autoComplete="username" value={email} onChange={e=>setEmail(e.target.value)} required/>
      </label>}
      {error && <p role="alert" className="mt-4 text-sm text-red-700">{error}</p>}
      {!sent && <button disabled={busy} className="mt-6 w-full rounded-lg bg-indigo-600 px-4 py-3 font-semibold text-white">
        {busy ? 'Please wait...' : verified ? 'Update password' : 'Send reset link'}
      </button>}
      {!verified && <Link to="/login" className="mt-4 block text-center text-sm text-slate-600">Back to sign in</Link>}
    </form>
  </div>
}

function Login() {
  const nav = useNavigate()
  const [params] = useSearchParams()
  const oauthState = params.get('oauth_state')
  const signup = !oauthState && params.get('mode') === 'signup'
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [pendingEmail, setPendingEmail] = useState('')
  const [busy, setBusy] = useState(false)
  const [message, setMessage] = useState(params.get('updated') === '1' ? 'Sign in with your new password.' : '')
  const emailRedirectTo = window.location.origin + '/login'

  async function completeOAuth(session: Session) {
    if (!oauthState) return
    const response = await fetch(`${API}/oauth/authorize/complete?state=${encodeURIComponent(oauthState)}`, {
      method: 'POST', headers: { Authorization: `Bearer ${session.access_token}` }
    })
    const result = await response.json()
    if (!response.ok) throw new Error(result.detail || 'OAuth authorization failed')
    window.location.assign(result.redirect_uri)
  }

  useEffect(() => {
    if (!supabase || !oauthState) return
    let active = true
    supabase.auth.getSession().then(({data}) => {
      if (active && data.session) completeOAuth(data.session).catch(e => toast.error(e.message))
    })
    return () => { active = false }
  }, [oauthState])

  function showConfirmation(address: string) {
    setPendingEmail(address)
    setPassword('')
    setMessage('')
  }

  function changeMode(register: boolean) {
    setPassword('')
    setPendingEmail('')
    setMessage('')
    nav(register ? '/login?mode=signup' : '/login', {replace: true})
  }

  function reportError(error: {code?: string, message: string}) {
    if (error.code === 'email_address_not_authorized') {
      setMessage('The email service cannot send to this address. Please contact the site administrator.')
    } else if (error.code === 'invalid_credentials') {
      setMessage('Invalid login credentials. Check your email and password, or use Forgot password to reset it.')
    } else {
      setMessage(error.message)
    }
  }

  async function submit(e: React.FormEvent) {
    e.preventDefault()
    if (busy) return
    if (!supabase) return setMessage('Authentication is not configured.')
    setBusy(true)
    setMessage('')
    try {
      if (pendingEmail) {
        const {error} = await supabase.auth.resend({
          type: 'signup', email: pendingEmail, options: {emailRedirectTo}
        })
        if (error) return reportError(error)
        setMessage('Confirmation requested. Check your inbox and spam folder.')
        return
      }
      const credentials = {email: email.trim(), password}
      const {data, error} = signup
        ? await supabase.auth.signUp({...credentials, options: {emailRedirectTo}})
        : await supabase.auth.signInWithPassword(credentials)
      if (error) {
        if (error.code === 'email_not_confirmed') return showConfirmation(credentials.email)
        return reportError(error)
      }
      if (signup && !data.session) return showConfirmation(credentials.email)
      if (!data.session) return setMessage('Sign-in did not complete. Please try again.')
      if (oauthState) await completeOAuth(data.session)
      else nav('/dashboard', {replace: true})
    } catch (error) {
      setMessage(error instanceof Error ? error.message : 'Please try again.')
    } finally {
      setBusy(false)
    }
  }

  if (!oauthState && params.get('mode') === 'forgot') return <PasswordRecovery address={email}/>
  const title = pendingEmail ? 'Check your email' : oauthState ? 'Authorize InvoiceFlow' : signup ? 'Create your account' : 'Welcome back'
  const action = pendingEmail ? 'Resend confirmation' : oauthState ? 'Authorize' : signup ? 'Create account' : 'Sign in'
  return <div className="grid min-h-screen place-items-center bg-slate-50 p-5">
    <form onSubmit={submit} className="w-full max-w-md rounded-2xl border bg-white p-7">
      <Logo/>
      <h1 className="mt-8 text-2xl font-bold">{title}</h1>
      {pendingEmail ? <p className="mt-4 text-sm text-slate-600">
        Open the confirmation link sent to {pendingEmail} before signing in. Check your spam folder too.
        If you already verified this address, sign in with your existing password.
      </p> : <>
        <label className="mt-6 block text-sm font-semibold">Email
          <input className="mt-2 w-full rounded-lg border px-3 py-2.5" type="email" autoComplete="username" value={email} onChange={e=>setEmail(e.target.value)} required/>
        </label>
        <label className="mt-4 block text-sm font-semibold">Password
          <input className="mt-2 w-full rounded-lg border px-3 py-2.5" type="password" autoComplete={signup ? 'new-password' : 'current-password'} value={password} onChange={e=>setPassword(e.target.value)} minLength={signup ? 6 : undefined} required/>
        </label>
      </>}
      {message && <p role="status" className="mt-4 text-sm text-slate-700">{message}</p>}
      <button disabled={busy} className="mt-6 w-full rounded-lg bg-indigo-600 px-4 py-3 font-semibold text-white">{busy ? 'Please wait...' : action}</button>
      {!signup && !oauthState && !pendingEmail && <Link to="/login?mode=forgot" onClick={()=>setPassword('')} className="mt-4 block text-center text-sm text-indigo-600">Forgot password?</Link>}
      {(!oauthState || pendingEmail) && <button type="button" disabled={busy} className="mt-4 w-full text-sm text-slate-600"
        onClick={()=>oauthState ? setPendingEmail('') : changeMode(!signup && !pendingEmail)}>
        {pendingEmail ? 'Back to sign in' : signup ? 'Sign in instead' : 'Create an account'}
      </button>}
    </form>
  </div>
}
function Shell({children}:{children:React.ReactNode}){const nav=useNavigate();const[open,setOpen]=useState(false);return <div className="min-h-screen bg-slate-50"><aside className={`fixed inset-y-0 left-0 z-40 w-60 bg-slate-950 p-5 transition-transform md:translate-x-0 ${open?'translate-x-0':'-translate-x-full'}`}><div className="flex justify-between"><Logo light/><button className="text-slate-400 md:hidden" onClick={()=>setOpen(false)}><X/></button></div><nav className="mt-9 space-y-1">{[['Dashboard','/dashboard',LayoutDashboard],['Invoices','/invoices',ReceiptText],['Connect Claude','/connect',Unplug]].map(([l,p,I]:any)=><Link key={p} to={p} className="flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm text-slate-300 hover:bg-white/10" ><I size={18}/>{l}</Link>)}</nav><button className="absolute bottom-5 flex gap-3 px-3 text-sm text-slate-400" onClick={async()=>{await supabase?.auth.signOut();nav('/')}}><LogOut size={18}/>Sign out</button></aside><div className="md:pl-60"><header className="flex h-16 items-center border-b bg-white px-5"><button className="md:hidden" onClick={()=>setOpen(true)}><Menu/></button></header><main className="p-5 md:p-8">{children}</main></div></div>}
function Status({status}:{status:string}){const c=status==='Paid'?'bg-emerald-50 text-emerald-700':status==='Draft'?'bg-slate-100 text-slate-600':'bg-amber-50 text-amber-700';return <span className={`rounded-full px-2 py-1 text-xs font-semibold ${c}`}>{status}</span>}
function Dashboard(){const[data,setData]=useState<any>();useEffect(()=>{api('/api/dashboard').then(setData).catch(e=>toast.error(e.message))},[]);if(!data)return <div className="animate-pulse h-64 rounded-xl bg-slate-200"/>;return <div><div className="flex justify-between"><div><h1 className="text-2xl font-bold">Dashboard</h1><p className="text-sm text-slate-500">Invoice overview</p></div><Link className="rounded-lg bg-indigo-600 px-4 py-2.5 font-semibold text-white" to="/invoices/new"><Plus className="inline" size={16}/> New invoice</Link></div><div className="mt-7 grid gap-4 sm:grid-cols-2 xl:grid-cols-4">{[['Total invoiced',data.total_invoiced],['Total paid',data.total_paid],['Outstanding',data.outstanding],['Total invoices',data.total_invoices]].map(([l,v])=><div className="rounded-xl border bg-white p-5" key={l as string}><p className="text-sm text-slate-500">{l}</p><p className="mt-4 text-2xl font-bold">{String(l).includes('invoices')?v:`₹${Number(v).toLocaleString('en-IN')}`}</p></div>)}</div><div className="mt-6 overflow-x-auto rounded-xl border bg-white"><table className="w-full text-left text-sm"><thead className="border-b bg-slate-50"><tr><th className="px-5 py-3">Invoice</th><th>Client</th><th>Amount</th><th>Due</th><th>Status</th></tr></thead><tbody>{data.recent.map((r:any)=><tr className="border-b" key={r.id}><td className="px-5 py-4"><Link className="font-semibold" to={`/invoices/${r.id}`}>{r.invoice_number}</Link></td><td>{r.clients?.name||'—'}</td><td>₹{Number(r.total_amount).toLocaleString('en-IN')}</td><td>{r.due_date}</td><td><Status status={r.status}/></td></tr>)}</tbody></table>{!data.recent.length&&<p className="p-10 text-center text-sm text-slate-500">No invoices yet</p>}</div></div>}
function Invoices(){const[rows,setRows]=useState<any[]>([]);const[search,setSearch]=useState('');const[status,setStatus]=useState('');useEffect(()=>{api('/api/invoices'+(status?`?status=${status}`:'')).then(setRows).catch(e=>toast.error(e.message))},[status]);const filtered=rows.filter(r=>r.invoice_number?.toLowerCase().includes(search.toLowerCase())||r.clients?.name?.toLowerCase().includes(search.toLowerCase()));async function del(id:string){if(confirm('Delete this invoice?')){await api(`/api/invoices/${id}`,{method:'DELETE'});setRows(rows.filter(r=>r.id!==id));toast.success('Deleted')}}async function duplicate(id:string){try{await api(`/api/invoices/${id}/duplicate`,{method:'POST'});const refreshed=await api('/api/invoices'+(status?`?status=${status}`:''));setRows(refreshed);toast.success('Invoice duplicated')}catch(e:any){toast.error(e.message)}}
async function copyPublicLink(r:any){try{const published=await api(`/api/invoices/${r.id}/publish`,{method:'POST'});await navigator.clipboard.writeText(published.public_url);toast.success('Public link copied')}catch(e:any){toast.error(e.message)}}
return <div><div className="flex items-end justify-between"><div><h1 className="text-2xl font-bold">Invoices</h1><p className="text-sm text-slate-500">Manage and publish invoices</p></div><Link className="rounded-lg bg-indigo-600 px-4 py-2.5 font-semibold text-white" to="/invoices/new"><Plus className="inline" size={16}/> Create invoice</Link></div><div className="mt-7 rounded-xl border bg-white"><div className="flex gap-3 border-b p-4"><div className="relative flex-1"><Search className="absolute left-3 top-3 text-slate-400" size={16}/><input className="w-full rounded-lg border py-2 pl-9 pr-3" placeholder="Search" value={search} onChange={e=>setSearch(e.target.value)}/></div><select className="rounded-lg border px-3" value={status} onChange={e=>setStatus(e.target.value)}><option value="">All statuses</option>{['Draft','Unpaid','Paid','Overdue'].map(s=><option key={s}>{s}</option>)}</select></div><div className="overflow-x-auto"><table className="w-full text-left text-sm"><thead className="border-b bg-slate-50"><tr><th className="px-5 py-3">Invoice</th><th>Client</th><th>Amount</th><th>Due</th><th>Status</th><th className="px-5 text-right">Actions</th></tr></thead><tbody>{filtered.map(r=><tr className="border-b" key={r.id}><td className="px-5 py-4 font-semibold"><Link to={`/invoices/${r.id}`}>{r.invoice_number}</Link></td><td>{r.clients?.name||'—'}</td><td>₹{Number(r.total_amount).toLocaleString('en-IN')}</td><td>{r.due_date}</td><td><Status status={r.status}/></td><td className="px-5 text-right"><button title="Copy public link" onClick={()=>copyPublicLink(r)} className="p-2 text-indigo-600"><Copy size={16}/></button><button title="Duplicate" onClick={()=>duplicate(r.id)} className="p-2 text-slate-500"><Copy size={16}/></button><button title="Delete" onClick={()=>del(r.id)} className="p-2 text-red-500"><Trash2 size={16}/></button></td></tr>)}</tbody></table>{!filtered.length&&<p className="p-10 text-center text-sm text-slate-500">No matching invoices</p>}</div></div></div>}
// Keep empty fields and fractional digits intact while the user types.
function numericDraft(value: string) {
  return value.replace(/^(-?)0+(?=[0-9])/, '$1')
}

function Editor(){const{id}=useParams();const nav=useNavigate();const newInvoice=id==='new';const today=new Date().toISOString().slice(0,10);const due=new Date(Date.now()+15*864e5).toISOString().slice(0,10);const[client,setClient]=useState({name:'',email:''});const[number,setNumber]=useState('');const[issue,setIssue]=useState(today);const[date,setDate]=useState(due);const[currency,setCurrency]=useState('INR');const[items,setItems]=useState([{description:'',quantity:'1',unit_price:'0'}]);const[tax,setTax]=useState('0');const[discount,setDiscount]=useState('0');const[notes,setNotes]=useState('Thank you for your business.');useEffect(()=>{if(!newInvoice)api(`/api/invoices/${id}`).then(r=>{setClient({name:r.clients?.name||'',email:r.clients?.email||''});setNumber(r.invoice_number);setIssue(r.issue_date);setDate(r.due_date);setCurrency(r.currency);setItems(r.invoice_line_items.map((i:any)=>({description:i.description,quantity:String(Number(i.quantity)),unit_price:String(Number(i.unit_price))})));setTax(String(Number(r.tax_percent)));setDiscount(String(Number(r.discount_amount)));setNotes(r.notes||'')}).catch(e=>toast.error(e.message))},[id]);const subtotal=useMemo(()=>items.reduce((s,i)=>s+Number(i.quantity)*Number(i.unit_price),0),[items]);const taxAmount=Math.max(subtotal-Number(discount),0)*Number(tax)/100;const total=Math.max(subtotal-Number(discount),0)+taxAmount;async function save(publish=false){try{const payload={client,invoice_number:number||null,issue_date:issue,due_date:date,currency,line_items:items.filter(i=>i.description).map(i=>({...i,quantity:Number(i.quantity),unit_price:Number(i.unit_price)})),tax_percent:Number(tax),discount_amount:Number(discount),notes,payment_instructions:'Please pay by the due date.'};const r=await api(newInvoice?'/api/invoices':`/api/invoices/${id}`,{method:newInvoice?'POST':'PUT',body:JSON.stringify(payload)});if(publish)await api(`/api/invoices/${r.id}/publish`,{method:'POST'});toast.success(publish?'Invoice published':'Invoice saved');nav(`/invoices/${r.id}`)}catch(e:any){toast.error(e.message)}}async function paid(){await api(`/api/invoices/${id}/paid`,{method:'POST'});toast.success('Marked as paid')}async function downloadPdf(){if(!supabase||newInvoice)return;const session=(await supabase.auth.getSession()).data.session;if(!session)return;const response=await fetch(`${API}/api/invoices/${id}/pdf`,{headers:{Authorization:`Bearer ${session.access_token}`}});if(!response.ok){toast.error('PDF download failed');return}const blob=await response.blob();const url=URL.createObjectURL(blob);const link=document.createElement('a');link.href=url;link.download=`${number||'invoice'}.pdf`;link.click();URL.revokeObjectURL(url)}
return <div><div className="flex items-center justify-between"><div><Link className="text-sm text-slate-500" to="/invoices">← Invoices</Link><h1 className="mt-2 text-2xl font-bold">{newInvoice?'Create invoice':'Edit invoice'}</h1></div><div className="flex gap-2"><button className="rounded-lg border px-4 py-2.5 text-sm font-semibold" onClick={()=>save(false)}>Save</button>{!newInvoice&&<><button className="rounded-lg border px-4 py-2.5 text-sm font-semibold" onClick={downloadPdf}><Download className="inline" size={15}/> PDF</button><button className="rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white" onClick={()=>save(true)}><Send className="inline" size={15}/> Publish</button></>}</div></div><div className="mt-7 grid gap-6 lg:grid-cols-[1fr_380px]"><div className="rounded-xl border bg-white p-6"><div className="grid gap-4 sm:grid-cols-2"><label className="text-sm font-semibold">Client name<input className="mt-2 w-full rounded-lg border px-3 py-2.5" value={client.name} onChange={e=>setClient({...client,name:e.target.value})}/></label><label className="text-sm font-semibold">Client email<input className="mt-2 w-full rounded-lg border px-3 py-2.5" type="email" value={client.email} onChange={e=>setClient({...client,email:e.target.value})}/></label><label className="text-sm font-semibold">Invoice number<input className="mt-2 w-full rounded-lg border px-3 py-2.5" value={number} onChange={e=>setNumber(e.target.value)} placeholder="Auto-generated"/></label><label className="text-sm font-semibold">Currency<select className="mt-2 w-full rounded-lg border px-3 py-2.5" value={currency} onChange={e=>setCurrency(e.target.value)}>{['INR','USD','EUR','GBP'].map(c=><option key={c}>{c}</option>)}</select></label><label className="text-sm font-semibold">Issue date<input type="date" className="mt-2 w-full rounded-lg border px-3 py-2.5" value={issue} onChange={e=>setIssue(e.target.value)}/></label><label className="text-sm font-semibold">Due date<input type="date" className="mt-2 w-full rounded-lg border px-3 py-2.5" value={date} onChange={e=>setDate(e.target.value)}/></label></div><div className="mt-7 flex justify-between"><h2 className="font-bold">Line items</h2><button className="text-sm font-semibold text-indigo-600" onClick={()=>setItems([...items,{description:'',quantity:'1',unit_price:'0'}])}>+ Add item</button></div><div className="mt-3 space-y-2">{items.map((i,idx)=><div className="grid gap-2 sm:grid-cols-[1fr_90px_120px_32px]" key={idx}><input className="rounded-lg border px-3 py-2.5" placeholder="Service" value={i.description} onChange={e=>setItems(items.map((x,n)=>n===idx?{...x,description:e.target.value}:x))}/><input className="rounded-lg border px-3 py-2.5" type="number" step="any" min="0" value={i.quantity} onChange={e=>setItems(items.map((x,n)=>n===idx?{...x,quantity:numericDraft(e.target.value)}:x))}/><input className="rounded-lg border px-3 py-2.5" type="number" step="any" min="0" value={i.unit_price} onChange={e=>setItems(items.map((x,n)=>n===idx?{...x,unit_price:numericDraft(e.target.value)}:x))}/><button onClick={()=>setItems(items.filter((_,n)=>n!==idx))}><Trash2 className="text-slate-400" size={16}/></button></div>)}</div><div className="mt-5 grid gap-4 sm:grid-cols-2"><label className="text-sm font-semibold">Tax %<input className="mt-2 w-full rounded-lg border px-3 py-2.5" type="number" step="any" min="0" max="100" value={tax} onChange={e=>setTax(numericDraft(e.target.value))}/></label><label className="text-sm font-semibold">Discount<input className="mt-2 w-full rounded-lg border px-3 py-2.5" type="number" step="any" min="0" value={discount} onChange={e=>setDiscount(numericDraft(e.target.value))}/></label><label className="text-sm font-semibold sm:col-span-2">Notes<textarea className="mt-2 min-h-20 w-full rounded-lg border px-3 py-2.5" value={notes} onChange={e=>setNotes(e.target.value)}/></label></div></div><aside className="h-fit rounded-xl border bg-white p-6"><p className="text-xs font-bold text-slate-400">INVOICE PREVIEW</p><div className="mt-6"><p className="text-lg font-bold">My Business</p><p className="mt-5 text-xs text-slate-400">BILL TO</p><p className="font-semibold">{client.name||'Client name'}</p><p className="text-sm text-slate-500">{client.email}</p><div className="mt-6 space-y-3 border-t pt-5 text-sm">{items.map((i,n)=><div className="flex justify-between" key={n}><span>{i.description||'Line item'}</span><b>₹{(Number(i.quantity)*Number(i.unit_price)).toLocaleString('en-IN')}</b></div>)}</div><div className="mt-6 border-t pt-4 text-sm"><div className="flex justify-between py-1"><span>Subtotal</span><b>₹{subtotal.toLocaleString('en-IN')}</b></div><div className="flex justify-between py-1"><span>Tax ({Number(tax)}%)</span><b>₹{taxAmount.toLocaleString('en-IN')}</b></div><div className="mt-3 flex justify-between border-t pt-3 text-base"><b>Total</b><b>₹{total.toLocaleString('en-IN')}</b></div></div>{!newInvoice&&<button className="mt-5 w-full rounded-lg border px-4 py-2.5 font-semibold" onClick={paid}><Check className="inline" size={16}/> Mark as paid</button>}</div></aside></div></div>}
function Public(){const{token}=useParams();const[invoice,setInvoice]=useState<any>();useEffect(()=>{fetch(`${API}/api/public/invoices/${token}`).then(async r=>{if(!r.ok)throw new Error('Invoice unavailable');setInvoice(await r.json())}).catch(e=>toast.error(e.message))},[token]);if(!invoice)return <div className="grid min-h-screen place-items-center"><div className="h-8 w-8 animate-spin rounded-full border-2 border-indigo-600 border-t-transparent"/></div>;return <div className="min-h-screen bg-slate-100 p-5 md:p-10"><div className="mx-auto max-w-3xl"><div className="mb-4 text-right"><a className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 px-4 py-2.5 font-semibold text-white" href={`${API}/api/public/invoices/${token}/pdf`} target="_blank"><Download size={16}/>Download PDF</a></div><article className="rounded-xl border bg-white p-8 md:p-12"><div className="flex justify-between"><Logo/><div className="text-right"><h1 className="text-2xl font-bold">INVOICE</h1><p>{invoice.invoice_number}</p></div></div><div className="mt-10"><p className="text-xs text-slate-400">BILL TO</p><p className="font-bold">{invoice.clients?.name}</p><p className="text-sm text-slate-500">{invoice.clients?.email}</p></div><table className="mt-8 w-full text-left text-sm"><thead className="border-y"><tr><th className="py-3">Description</th><th>Qty</th><th>Price</th><th className="text-right">Amount</th></tr></thead><tbody>{invoice.invoice_line_items?.map((i:any)=><tr className="border-b" key={i.id}><td className="py-4">{i.description}</td><td>{i.quantity}</td><td>₹{Number(i.unit_price).toLocaleString('en-IN')}</td><td className="text-right font-semibold">₹{Number(i.line_total).toLocaleString('en-IN')}</td></tr>)}</tbody></table><div className="ml-auto mt-6 w-72 text-sm"><div className="flex justify-between py-2"><span>Subtotal</span><b>₹{Number(invoice.subtotal).toLocaleString('en-IN')}</b></div><div className="flex justify-between py-2"><span>Tax ({invoice.tax_percent}%)</span><b>₹{Number(invoice.tax_amount).toLocaleString('en-IN')}</b></div><div className="flex justify-between border-t pt-3 text-lg"><b>Total</b><b>₹{Number(invoice.total_amount).toLocaleString('en-IN')}</b></div></div><p className="mt-12 border-t pt-6 text-sm text-slate-500">{invoice.notes||'Thank you for your business.'}</p></article></div></div>}
function Connect(){const url=API+'/mcp';return <div className="max-w-5xl"><h1 className="text-2xl font-bold">Connect Claude</h1><p className="text-sm text-slate-500">Add InvoiceFlow as a remote MCP connector.</p><div className="mt-7 grid gap-6 lg:grid-cols-[1fr_320px]"><div className="space-y-6"><div className="rounded-xl border bg-white p-6"><h2 className="font-bold">MCP connection URL</h2><div className="mt-4 flex gap-2"><input readOnly className="min-w-0 flex-1 rounded-lg border px-3 py-2.5 text-xs" value={url}/><button className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-semibold text-white" onClick={async()=>{await navigator.clipboard.writeText(url);toast.success('Copied')}}><Copy className="inline" size={15}/> Copy</button></div></div><div className="rounded-xl border bg-white p-6"><h2 className="font-bold">Connect Claude</h2><ol className="mt-4 space-y-3 text-sm">{['Open Claude Settings → Integrations.','Add a custom connector.','Paste the MCP URL.','Complete authentication.','Ask Claude to create an invoice.'].map((t,i)=><li className="flex gap-3" key={t}><span className="grid h-7 w-7 place-items-center rounded-full bg-slate-100 text-xs font-bold">{i+1}</span><span>{t}</span></li>)}</ol></div><div className="rounded-xl bg-slate-950 p-6 text-sm leading-6 text-slate-200"><b>Example prompt</b><p className="mt-3">Create an invoice in InvoiceFlow for ABC Technologies for website development services. Add UI design ₹10,000, frontend ₹20,000, and deployment ₹5,000. Apply 18% GST, due in 15 days, and add a thank-you note. Save as draft.</p></div></div><aside className="space-y-6"><div className="rounded-xl border bg-white p-6"><h2 className="font-bold">MCP tools</h2><ul className="mt-4 space-y-2">{['create_invoice','list_invoices','get_invoice','update_invoice','publish_invoice','mark_invoice_paid'].map(t=><li className="rounded-lg bg-slate-50 px-3 py-2 font-mono text-xs" key={t}>{t}</li>)}</ul></div></aside></div></div>}
function LoginRoute({session}:{session:Session|null}) {
  const [params] = useSearchParams()
  return session && !params.get('oauth_state') ? <Navigate to="/dashboard" replace/> : <Login/>
}

function Protected({session,children}:{session:Session|null,children:React.ReactNode}){return session?<Shell>{children}</Shell>:<Navigate to="/login"/>}
export default function App() {
  const [session,setSession] = useState<Session|null>(null)
  const [recovering,setRecovering] = useState(false)
  const [ready,setReady] = useState(!supabase)
  useEffect(() => {
    if (!supabase) return
    const {data} = supabase.auth.onAuthStateChange((event, next) => {
      if (event === 'PASSWORD_RECOVERY' && next) setRecovering(true)
      if (!next) setRecovering(false)
      setSession(next)
      setReady(true)
    })
    return () => data.subscription.unsubscribe()
  }, [])
  if (!ready) return null
  if (recovering && session) return <PasswordRecovery verified/>
  return <Routes><Route path="/" element={<Landing/>}/><Route path="/login" element={<LoginRoute session={session}/>}/><Route path="/i/:token" element={<Public/>}/><Route path="/dashboard" element={<Protected session={session}><Dashboard/></Protected>}/><Route path="/invoices" element={<Protected session={session}><Invoices/></Protected>}/><Route path="/invoices/:id" element={<Protected session={session}><Editor/></Protected>}/><Route path="/connect" element={<Protected session={session}><Connect/></Protected>}/></Routes>}
