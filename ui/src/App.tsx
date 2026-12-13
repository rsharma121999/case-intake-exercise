import { useEffect, useRef, useState } from 'react';
import { AlertTriangle, ArrowDown, ArrowUp, Check, ChevronDown, CircleHelp, FileText, Search, ShieldCheck, Sparkles } from 'lucide-react';

type Option = { code: string; label: string };
type Field = { id: string; label: string; section: string; type: string; options?: Option[]; guidance?: string };
type Catalog = { sections: {id:string;label:string}[]; fields: Field[] };
type FieldResult = { status: string; value?: unknown; confidence?: string; note?: string; provenance?: {quote:string;start:number;end:number}[] };
type CaseItem = { case_index:number; label?:string; fields:Record<string,FieldResult> };
type DocumentItem = { id:string; title:string; cases:number; flags:string[] };
type Detail = {id:string;text:string;output:{cases:CaseItem[];flags?:string[]}};

const API = 'http://localhost:8080/api';
const displayValue = (value: unknown) => Array.isArray(value) ? value.join(', ') : value == null ? '' : String(value);

export default function App() {
  const [documents,setDocuments]=useState<DocumentItem[]>([]);
  const [catalog,setCatalog]=useState<Catalog|null>(null);
  const [activeId,setActiveId]=useState('');
  const [detail,setDetail]=useState<Detail|null>(null);
  const [caseIndex,setCaseIndex]=useState(0);
  const [selected,setSelected]=useState('');
  const [query,setQuery]=useState('');
  const [loading,setLoading]=useState(true);
  const [error,setError]=useState('');
  const docPane=useRef<HTMLDivElement>(null);
  const markRef=useRef<HTMLElement>(null);

  useEffect(()=>{
    Promise.all([fetch(`${API}/documents`).then(r=>{if(!r.ok)throw Error('Could not load documents');return r.json() as Promise<DocumentItem[]>}),fetch(`${API}/catalog`).then(r=>{if(!r.ok)throw Error('Could not load field catalog');return r.json() as Promise<Catalog>})])
      .then(([docs,cat])=>{setDocuments(docs);setCatalog(cat);if(docs[0])setActiveId(docs[0].id);setLoading(false)})
      .catch(()=>{setError('The review service is unavailable. Start the backend and refresh this page.');setLoading(false)});
  },[]);
  useEffect(()=>{if(!activeId)return;setLoading(true);setSelected('');setCaseIndex(0);fetch(`${API}/documents/${activeId}`).then(r=>{if(!r.ok)throw Error();return r.json() as Promise<Detail>}).then(setDetail).catch(()=>setError('This document could not be opened.')).finally(()=>setLoading(false));},[activeId]);
  const currentCase=detail?.output.cases[caseIndex];
  const result=currentCase?.fields[selected];
  useEffect(()=>{if(result?.provenance?.length){const span=result.provenance[0];const node=docPane.current?.querySelector(`[data-start="${span.start}"]`);node?.scrollIntoView({behavior:'smooth',block:'center'});}},[selected,caseIndex,result]);
  const activeDoc=documents.find(d=>d.id===activeId);
  const visibleDocuments=documents.filter(d=>`${d.id} ${d.title}`.toLowerCase().includes(query.toLowerCase()));
  const selectedRange=result?.provenance?.[0];
  const sections=catalog?.sections??[];
  const countRisk=currentCase?Object.values(currentCase.fields).filter(f=>f.status==='conflict'||(f.status==='extracted'&&f.confidence==='low')).length:0;

  function renderText(text:string){
    if(!selectedRange)return text;
    const {start,end}=selectedRange;
    return <>{text.slice(0,start)}<mark ref={markRef} data-start={start}>{text.slice(start,end)}</mark>{text.slice(end)}</>;
  }
  function control(field:Field,value:unknown){
    if(field.type==='coded')return <select aria-label={field.label} value={displayValue(value)} disabled><option value="">Select…</option>{field.options?.map(o=><option key={o.code} value={o.code}>{o.label}</option>)}</select>;
    if(field.type==='coded_multi')return <select aria-label={field.label} multiple value={Array.isArray(value)?value.map(String):[]} disabled>{field.options?.map(o=><option key={o.code} value={o.code}>{o.label}</option>)}</select>;
    if(field.type==='date')return <input aria-label={field.label} type="date" value={displayValue(value)} readOnly/>;
    if(field.type==='integer'||field.type==='number')return <input aria-label={field.label} type="number" value={displayValue(value)} readOnly/>;
    return <input aria-label={field.label} type="text" value={displayValue(value)} readOnly/>;
  }
  function statusPill(item?:FieldResult){
    if(!item||item.status==='unknown')return <span className="status muted"><CircleHelp size={13}/> Unknown</span>;
    if(item.status==='conflict')return <span className="status danger"><AlertTriangle size={13}/> Conflict</span>;
    return <span className={`confidence ${item.confidence??'low'}`}>{item.confidence??'low'} confidence</span>;
  }

  if(loading&&!catalog)return <div className="state"><div className="loader"/><p>Loading review workspace…</p></div>;
  if(error&&!catalog)return <div className="state error-state"><AlertTriangle/><h1>Workspace unavailable</h1><p>{error}</p></div>;
  return <main className="app-shell">
    <aside className="rail"><div className="brand-mark"><span>c</span></div><div className="rail-label">CASE<br/>INTAKE</div><div className="rail-bottom"><div className="avatar">AR</div></div></aside>
    <aside className="sidebar">
      <div className="workspace-label"><span className="workspace-dot"/> SAFETY OPERATIONS <ChevronDown size={14}/></div>
      <div className="side-heading"><div><p>Review queue</p><span>{documents.length} source reports</span></div><span className="queue-count">{documents.length}</span></div>
      <label className="searchbox"><Search size={15}/><input placeholder="Find a report" value={query} onChange={e=>setQuery(e.target.value)}/><kbd>⌘ K</kbd></label>
      <div className="list-caption">INCOMING REPORTS <span>⋯</span></div>
      <nav className="doc-list" aria-label="Reports">{visibleDocuments.map((doc,i)=><button className={`doc-row ${doc.id===activeId?'active':''}`} key={doc.id} onClick={()=>setActiveId(doc.id)}>
        <span className={`doc-icon ${doc.cases===0?'empty':''}`}><FileText size={16}/></span><span className="doc-info"><strong>{doc.id}<em>{doc.cases?`${doc.cases} case${doc.cases>1?'s':''}`:'No case'}</em></strong><small>{doc.title}</small></span>{i===0&&<span className="new-dot"/>}
      </button>)}</nav>
      <div className="sidebar-foot"><span className="connection"><i/> Fixtures connected</span><span>v1.0.0</span></div>
    </aside>
    <section className="main-view">
      <header className="topbar"><div className="breadcrumbs"><span>Case intake</span><b>/</b><strong>{activeId||'—'}</strong></div><div className="top-actions"><span className="env-tag"><span/> REVIEW MODE</span><button className="icon-button" aria-label="Help"><CircleHelp size={17}/></button><div className="avatar small">AR</div></div></header>
      <div className="content">
        <div className="page-title"><div><div className="eyebrow">SOURCE REPORT <span>·</span> {activeId}</div><h1>{activeDoc?.title||'Untitled report'}</h1><p>Review each extracted value against its source evidence.</p></div><div className="doc-date"><span>REVIEW STATUS</span><strong><i/> Needs review</strong></div></div>
        {detail?.output.flags?.length? <div className="notice"><Sparkles size={16}/><span>{detail.output.flags.map(f=>f.replaceAll('_',' ')).join(' · ')}</span></div>:null}
        {detail?.output.cases.length ? <>
          <div className="review-toolbar"><div className="case-tabs">{detail.output.cases.map((item,index)=><button key={item.case_index} className={index===caseIndex?'selected':''} onClick={()=>{setCaseIndex(index);setSelected('')}}>{item.label||`Case ${index+1}`}<span>{index===caseIndex?'Active':'Case'}</span></button>)}</div><div className="risk-indicator"><ShieldCheck size={15}/><span>{countRisk?`${countRisk} items need attention`:'No high risk fields'}</span></div></div>
          <div className="panes">
            <section className="source-card card"><div className="card-head"><div className="card-title"><span className="card-icon source"><FileText size={16}/></span><div><h2>Source document</h2><p>Original report · {detail.text.length.toLocaleString()} characters</p></div></div><span className="head-badge">SOURCE TEXT</span></div><div className="source-scroll" ref={docPane}><article className="source-text">{renderText(detail.text)}</article></div><div className="source-foot"><span><i className="legend-mark"/> Cited evidence</span><span>TXT · UTF-8</span></div></section>
            <section className="fields-card card"><div className="card-head"><div className="card-title"><span className="card-icon fields"><Check size={16}/></span><div><h2>Extracted fields</h2><p>{catalog?.fields.length} catalog fields <span>·</span> {currentCase?.label||`Case ${caseIndex+1}`}</p></div></div><span className="head-badge">CATALOG 1.0</span></div><div className="field-scroll">{sections.map(section=>{const sectionFields=(catalog?.fields??[]).filter(f=>f.section===section.id);if(!sectionFields.length)return null;return <div className="field-section" key={section.id}><div className="section-label">{section.label}<span>{sectionFields.length}</span></div>{sectionFields.map(field=>{const item=currentCase?.fields[field.id];const focused=selected===field.id;return <button key={field.id} className={`field-row ${focused?'focused':''} ${item?.status==='unknown'?'is-unknown':''} ${item?.status==='conflict'?'is-conflict':''}`} onClick={()=>setSelected(field.id)}><div className="field-top"><span className="field-label">{field.label}</span>{statusPill(item)}</div><div className="field-control" onClick={e=>e.stopPropagation()}>{control(field,item?.value)}</div>{field.guidance&&<span className="field-hint">{field.guidance}</span>}{item?.note&&<span className="field-note">{item.note}</span>}</button>})}</div>})}</div><footer className="field-footer"><span><ArrowUp size={13}/><ArrowDown size={13}/> Navigate fields</span><span>Read-only snapshot</span></footer></section>
          </div>
          <div className="bottom-note"><span><Sparkles size={14}/></span><p>Model suggestions are unverified. Confirm every value and its evidence before the case leaves review.</p><button onClick={()=>{const i=catalog?.fields.findIndex(f=>f.id===selected)??-1;const list=catalog?.fields??[];if(list.length)setSelected(list[Math.min(i+1,list.length-1)].id)}}>Next field <ArrowDown size={13}/></button></div>
        </>:detail&&<div className="empty-card"><div className="empty-icon"><ShieldCheck size={24}/></div><h2>No reportable case found</h2><p>This source report does not describe a patient who experienced an adverse event. The pipeline flagged it for reviewer confirmation.</p><span>{detail.output.flags?.join(' · ')||'No adverse event reported'}</span></div>}
      </div>
    </section>
  </main>;
}
