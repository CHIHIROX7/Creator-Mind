<script setup lang="ts">
import { RouterLink } from 'vue-router'
withDefaults(defineProps<{ mode: 'login' | 'register'; plain?: boolean }>(), { plain: false })
</script>

<template>
  <div v-if="plain"><slot /></div>
  <main v-else class="auth-page">
    <div class="auth-workspace">
      <section class="auth-story" aria-label="CreatorMind 创作空间">
        <div class="auth-brand">
          <svg viewBox="0 0 32 32" aria-hidden="true"><path d="M8 5h11l6 6v16H8zM19 5v7h6M12 17h9M12 22h7" /></svg>
          <div><strong>CreatorMind</strong><span>研究 · 写作 · 核对</span></div>
        </div>
        <div class="auth-editorial">
          <h2>让想法，<br />成篇。</h2>
        </div>
        <div class="auth-paper-stack" aria-hidden="true">
          <div class="auth-paper-back"></div>
          <div class="auth-paper">
            <div class="auth-paper-top"><span>创作手记 / 01</span><span>草稿</span></div>
            <p class="auth-paper-title">从一个好问题开始。</p>
            <div class="auth-paper-lines"><i></i><i></i><i></i></div>
            <div class="auth-paper-bottom"><span>灵感 → 草稿 → 作品</span><span>01</span></div>
          </div>
        </div>
        <ol class="auth-journey"><li><span>01</span>收集资料</li><li><span>02</span>提笔创作</li><li><span>03</span>核对成篇</li></ol>
      </section>
      <section class="auth-entry" aria-label="账号入口">
        <nav class="auth-tabs" aria-label="登录与注册">
          <RouterLink to="/login" :aria-current="mode === 'login' ? 'page' : undefined">登录</RouterLink>
          <RouterLink to="/register" :aria-current="mode === 'register' ? 'page' : undefined">创建账号</RouterLink>
        </nav>
        <div class="auth-form"><slot /></div>
      </section>
    </div>
    <footer class="auth-page-footer"><span>CreatorMind · 研究 / 写作 / 核对</span></footer>
  </main>
</template>

<style scoped>
.auth-page { min-height:100svh; display:flex; flex-direction:column; justify-content:center; padding:2.5rem; background:radial-gradient(ellipse at 12% 10%,#dce4d780,transparent 50%),#f4f3ec; color:#203e34; }
.auth-workspace { display:grid; grid-template-columns:1.04fr 1fr; width:min(1140px,100%); margin:auto; border:1px solid #d5dacd; border-radius:1rem; overflow:hidden; background:#fffef9; box-shadow:0 24px 70px -40px #173a3566; }
.auth-story { position:relative; padding:2.6rem 3rem 2rem; background:#21483c; color:#f1f0df; overflow:hidden; }
.auth-story::before { content:''; position:absolute; inset:0; pointer-events:none; opacity:0.07; background-image:repeating-linear-gradient(0deg,transparent 0 4px,#c3cfb5 5px,transparent 6px); }
.auth-brand,.auth-editorial,.auth-journey { position:relative; }
.auth-brand { display:flex; align-items:center; gap:0.9rem; }.auth-brand svg { width:2.8rem; height:2.8rem; padding:0.5rem; border:1px solid #b1c6a960; border-radius:0.6rem; fill:none; stroke:#d4dfc6; stroke-width:1.4; }
.auth-brand strong { display:block; font-family:Georgia,serif; font-size:1.5rem; line-height:1.1; }.auth-brand span { display:block; font-size:0.8rem; color:#bdd0b9; margin-top:0.35rem; letter-spacing:0.1em; }
.auth-editorial { margin-top:2.4rem; }
.auth-editorial h2 { font-family:SimSun,'Songti SC',serif; font-weight:400; font-size:clamp(2rem,3vw,2.7rem); line-height:1.5; margin:0.9rem 0; letter-spacing:0.02em; }

.auth-paper-stack { position:relative; margin:2rem 0 1.8rem 0.3rem; padding:0.5rem 1rem 0.8rem 0; }
.auth-paper-back { position:absolute; inset:0.8rem 0.4rem 0.4rem 0.8rem; background:#b9c9a7; transform:rotate(3deg); border-radius:0.2rem; }
.auth-paper { position:relative; padding:1.3rem 1.6rem 1rem; background:#f6f3e7; color:#375543; box-shadow:0 8px 18px #10281f40; transform:rotate(-3deg); border-radius:0.2rem; }
.auth-paper-top,.auth-paper-bottom { display:flex; justify-content:space-between; color:#7c8c6f; font-size:0.65rem; letter-spacing:0.08em; }
.auth-paper-top { border-bottom:1px solid #d5dbc8; padding-bottom:0.65rem; }.auth-paper-title { font-family:SimSun,serif; font-size:1.35rem; margin:1rem 0 0.8rem; }
.auth-paper-lines { display:grid; gap:0.5rem; }.auth-paper-lines i { height:1px; background:#d4dac6; }.auth-paper-lines i:last-child { width:65%; }

.auth-paper-bottom { margin-top:1.6rem; border-top:1px solid #d5dbc8; padding-top:0.6rem; }
.auth-journey { display:flex; justify-content:space-between; gap:0.6rem; font-size:0.8rem; color:#c4d2bc; list-style:none; padding:0; border-top:1px solid #a8c0a640; padding-top:1.1rem; }.auth-journey span { font-family:Georgia,serif; color:#91ac84; margin-right:0.5rem; font-style:italic; }
.auth-entry { display:flex; flex-direction:column; min-width:0; padding:2.7rem 3.2rem 1.7rem; }.auth-tabs { display:flex; gap:2rem; border-bottom:1px solid #e1e4d8; font-size:0.9rem; }.auth-tabs a { padding:0 0 0.8rem; color:#879282; border-bottom:2px solid transparent; }.auth-tabs a[aria-current=page] { border-color:#42654c; color:#274e3c; font-weight:600; }
.auth-form { margin:auto 0; padding:2.4rem 0 1.8rem; }.auth-form :deep(h1) { font-family:SimSun,'Songti SC',serif; font-size:2rem; font-weight:600; color:#203f32; letter-spacing:0.015em; }
.auth-form :deep(input) { background:#fffefa; border-color:#d6ddcd; border-radius:0.45rem; min-height:3.1rem; transition:border-color 150ms,box-shadow 150ms; }.auth-form :deep(input:focus-visible) { border-color:#6a8a62; box-shadow:0 0 0 3px #8da98226; outline:none; }
.auth-form :deep(.btn-primary) { border-radius:0.45rem; min-height:3rem; }.auth-form :deep(a:focus-visible),.auth-tabs a:focus-visible { outline:2px solid #77986b; outline-offset:4px; }

.auth-page-footer { display:flex; justify-content:space-between; gap:1rem; width:min(1140px,100%); margin:1rem auto 0; font-size:0.7rem; color:#88917d; }
@media(min-width:1000px) and (min-height:850px) { .auth-workspace { min-height:630px; }.auth-editorial { margin-top:3rem; }.auth-paper-stack { margin-top:2.5rem; } }
@media(max-width:850px) { .auth-page { padding:1.5rem; }.auth-story { padding:2rem; }.auth-entry { padding:2rem; }.auth-editorial h2 { font-size:2rem; }.auth-journey { flex-wrap:wrap; }.auth-page-footer span:last-child { display:none; } }
@media(max-width:650px) { .auth-page { padding:1rem; }.auth-workspace { grid-template-columns:1fr; }.auth-story { padding:1.4rem 1.5rem; }.auth-brand strong { font-size:1.3rem; }.auth-editorial { margin-top:1.3rem; }.auth-editorial h2 { font-size:1.7rem; margin:0.6rem 0 0; }.auth-editorial h2 br { display:none; }.auth-paper-stack,.auth-journey { display:none; }.auth-entry { padding:1.5rem; }.auth-form { padding:1.8rem 0; }.auth-form :deep(h1) { font-size:1.7rem; }.auth-page-footer { font-size:0.65rem; } }
</style>
