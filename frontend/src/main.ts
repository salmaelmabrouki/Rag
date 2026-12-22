import { bootstrapApplication } from '@angular/platform-browser';
import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClient, HttpClientModule } from '@angular/common/http';

type Citation = { document: string; page: number | null; excerpt: string };
type Message = { role: 'user' | 'assistant'; text: string; citations?: Citation[] };

@Component({ selector: 'app-root', standalone: true, imports: [CommonModule, FormsModule, HttpClientModule], template: `
<main class="shell">
  <header><div class="mark">م</div><div><h1>Assistant administratif</h1><p>Documents officiels du Maroc · Français / العربية</p></div><span class="badge">RAG</span></header>
  <section class="workspace">
    <aside><h2>Documents</h2><p class="muted">Importez des PDF pour interroger leur contenu.</p><label class="upload">＋ Ajouter un PDF<input type="file" accept="application/pdf,.pdf" (change)="upload($event)" [disabled]="busy"></label><p class="status" *ngIf="status">{{status}}</p><div class="doc" *ngFor="let d of documents"><span class="pdf">PDF</span><span class="filename">{{d.filename}}</span><button class="remove" (click)="remove(d.id)" title="Supprimer">×</button></div><p class="muted empty" *ngIf="documents.length===0">Aucun document indexé.</p></aside>
    <section class="chat"><div class="intro" *ngIf="messages.length===0"><div class="spark">✦</div><h2>Que souhaitez-vous savoir ?</h2><p>Posez une question sur vos documents administratifs. Les réponses incluent leurs sources.</p><div class="examples"><button (click)="question='Quels documents faut-il fournir ?'">Quels documents faut-il fournir ?</button><button (click)="question='ما هي الوثائق المطلوبة؟'">ما هي الوثائق المطلوبة؟</button></div></div>
    <div class="messages"><article *ngFor="let m of messages" [class.user]="m.role==='user'" [class.assistant]="m.role==='assistant'"><div class="bubble"><div class="role">{{m.role==='user'?'Vous':'Assistant'}}</div><p>{{m.text}}</p><div class="citations" *ngIf="m.citations?.length"><div class="cite-title">Sources</div><div class="cite" *ngFor="let c of m.citations"><b>{{c.document}}</b><span> · page {{c.page}}</span><small>{{c.excerpt}}…</small></div></div></div></article><div class="thinking" *ngIf="busy">Recherche dans les documents…</div></div>
    <form class="composer" (ngSubmit)="send()"><select [(ngModel)]="language" name="language" aria-label="Langue de réponse"><option value="auto">Auto</option><option value="fr">FR</option><option value="ar">AR</option></select><input name="question" [(ngModel)]="question" placeholder="Écrivez votre question…" [disabled]="busy"/><button type="submit" [disabled]="busy || !question.trim()">Envoyer <span>➜</span></button></form><div class="footnote">Les réponses sont générées à partir des passages retrouvés. Vérifiez toujours les sources officielles.</div></section>
  </section>
</main>` })
class AppComponent {
  question = ''; language = 'auto'; busy = false; status = ''; messages: Message[] = []; documents: {id:string;filename:string}[] = [];
  constructor(private http: HttpClient) { this.loadDocuments(); }
  loadDocuments() { this.http.get<{id:string;filename:string}[]>('/api/documents').subscribe({next: d => this.documents=d, error: () => {}}); }
  upload(event: Event) { const file=(event.target as HTMLInputElement).files?.[0]; if(!file)return; const data=new FormData(); data.append('file',file); this.busy=true;this.status='Indexation du PDF…';this.http.post<{filename:string;chunks:number}>('/api/documents/upload',data).subscribe({next:r=>{this.status=`${r.filename} indexé (${r.chunks} passages).`;this.busy=false;this.loadDocuments();},error:e=>{this.status=e.error?.detail||'Échec de l’indexation.';this.busy=false;}}); }
  remove(id:string) { this.http.delete('/api/documents/'+id).subscribe({next:()=>this.loadDocuments(),error:()=>this.status='Suppression impossible.'}); }
  send() { const q=this.question.trim(); if(!q||this.busy)return;this.messages.push({role:'user',text:q});this.question='';this.busy=true;this.http.post<{answer:string;citations:Citation[]}>('/api/chat',{question:q,language:this.language}).subscribe({next:r=>{this.messages.push({role:'assistant',text:r.answer,citations:r.citations});this.busy=false;},error:e=>{this.messages.push({role:'assistant',text:e.error?.detail||'Impossible de répondre. Vérifiez que le serveur et la clé API sont configurés.'});this.busy=false;}}); }
}
bootstrapApplication(AppComponent).catch(console.error);
