<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { api, request, type Source } from '@/api/client'
import { worksApi, type Work } from '@/api/works'
import { useAuthStore } from '@/stores/auth'

interface Post {
  id: string; kind: 'work' | 'material'; work_kind: string | null; title: string; description: string
  content: string; data: Record<string, unknown> | null; author_id: string; author_name: string
  allow_download: boolean; source_filename: string | null; source_content_type: string | null; source_url: string | null
  like_count: number; comment_count: number; liked: boolean; favorited: boolean; created_at: string
}
interface Comment { id: string; user_id: string; author_name: string; content: string; created_at: string; can_delete: boolean }
interface Message { id: string; sender_id: string; recipient_id: string; content: string; created_at: string }
interface Contact { user_id: string; username: string; display_name: string; last_message: string; created_at: string; unread: number }
type FeedTab = 'all' | 'work' | 'material' | 'mine' | 'saved' | 'messages'

const router = useRouter()
const auth = useAuthStore()
const activeTab = ref<FeedTab>('all')
const posts = ref<Post[]>([])
const works = ref<Work[]>([])
const sources = ref<Source[]>([])
const contacts = ref<Contact[]>([])
const contactFilter = ref('')
const comments = ref<Record<string, Comment[]>>({})
const commentDrafts = ref<Record<string, string>>({})
const expandedComments = ref('')
const page = ref(0)
const total = ref(0)
const loading = ref(false)
const error = ref('')
const feedback = ref('')
let feedbackTimer: number | undefined
function announce(message: string) {
  feedback.value = message
  window.clearTimeout(feedbackTimer)
  feedbackTimer = window.setTimeout(() => { feedback.value = '' }, 2800)
}
const busyId = ref('')
const showPublish = ref(false)
const publishDialog = ref<HTMLDialogElement>()
const editId = ref('')
const publishKind = ref<'work' | 'material'>('work')
const selectedAsset = ref('')
const formTitle = ref('')
const formDescription = ref('')
const allowDownload = ref(false)
const messageUser = ref<{ user_id: string; display_name: string; username: string }>()
const messageRows = ref<Message[]>([])
const messageDraft = ref('')
const messageScroll = ref<HTMLElement>()
const threadLoading = ref(false)
let feedRequest = 0
let threadRequest = 0
let messageRefreshTimer: number | undefined
const pageSize = 12
const tabs: { id: FeedTab; label: string }[] = [
  { id: 'all', label: '全部' }, { id: 'work', label: '作品' }, { id: 'material', label: '素材' },
  { id: 'mine', label: '我的发布' }, { id: 'saved', label: '我的收藏' }, { id: 'messages', label: '私信' },
]
const selectedItems = computed(() => publishKind.value === 'work' ? works.value : sources.value)
const visibleContacts = computed(() => contacts.value.filter(contact => `${contact.display_name} ${contact.username}`.toLocaleLowerCase().includes(contactFilter.value.trim().toLocaleLowerCase())))
const isEditing = computed(() => !!editId.value)

watch(showPublish, (open) => {
  const dialog = publishDialog.value
  if (!dialog) return
  if (open && !dialog.open) dialog.showModal()
  else if (!open && dialog.open) dialog.close()
})

async function loadPosts(nextPage = page.value) {
  const requestId = ++feedRequest
  loading.value = true; error.value = ''; posts.value = []; total.value = 0
  try {
    const params = new URLSearchParams({ offset: String(nextPage * pageSize), limit: String(pageSize) })
    if (activeTab.value === 'work' || activeTab.value === 'material') params.set('kind', activeTab.value)
    if (activeTab.value === 'mine') params.set('mine', 'true')
    if (activeTab.value === 'saved') params.set('saved', 'true')
    const response = await request<{ items: Post[]; total: number }>(`/community/posts?${params}`, {}, { private: true })
    if (requestId !== feedRequest) return
    posts.value = response.items; total.value = response.total; page.value = nextPage
  } catch (cause) { if (requestId === feedRequest) error.value = cause instanceof Error ? cause.message : '广场内容加载失败' }
  finally { if (requestId === feedRequest) loading.value = false }
}

async function loadContacts() {
  try { contacts.value = await request<Contact[]>('/community/messages', {}, { private: true }) }
  catch (cause) { error.value = cause instanceof Error ? cause.message : '私信列表加载失败' }
}

async function changeTab(tab: FeedTab) {
  activeTab.value = tab; expandedComments.value = ''
  if (tab === 'messages') await loadContacts()
  else await loadPosts(0)
}

async function openPublish(post?: Post) {
  error.value = ''
  if (!post) try {
    const [workRows, sourceRows] = await Promise.all([worksApi.list(), api.listSources(100, 0)])
    works.value = workRows; sources.value = sourceRows.filter(source => source.status === 'ready')
  } catch (cause) { error.value = cause instanceof Error ? cause.message : '个人库读取失败'; return }
  editId.value = post?.id ?? ''
  if (post) {
    publishKind.value = post.kind; formTitle.value = post.title; formDescription.value = post.description
    allowDownload.value = post.allow_download; selectedAsset.value = ''
  } else {
    publishKind.value = 'work'; formTitle.value = ''; formDescription.value = ''; allowDownload.value = false
    selectedAsset.value = works.value[0]?.id ?? ''
    formTitle.value = works.value[0]?.title ?? ''
  }
  showPublish.value = true
}

async function submitPost() {
  if (busyId.value) return
  if (!isEditing.value && !selectedAsset.value) { error.value = '请先选择要发布的作品或素材'; return }
  busyId.value = editId.value || 'publish'; error.value = ''
  try {
    if (isEditing.value) {
      await request(`/community/posts/${editId.value}`, { method: 'PATCH', body: JSON.stringify({ title: formTitle.value.trim(), description: formDescription.value.trim(), allow_download: allowDownload.value }) }, { private: true })
    } else {
      await request('/community/posts', { method: 'POST', body: JSON.stringify({
        kind: publishKind.value, ...(publishKind.value === 'work' ? { work_id: selectedAsset.value } : { source_id: selectedAsset.value }),
        title: formTitle.value.trim() || undefined, description: formDescription.value.trim(), allow_download: allowDownload.value,
      }) }, { private: true })
    }
    showPublish.value = false; announce(isEditing.value ? '分享设置已更新' : '已发布到广场'); await loadPosts(0)
  } catch (cause) { error.value = cause instanceof Error ? cause.message : '发布失败，请重试' }
  finally { busyId.value = '' }
}

async function removePost(post: Post) {
  if (!window.confirm(`确定从广场撤下「${post.title}」吗？`)) return
  busyId.value = post.id
  try { await request(`/community/posts/${post.id}`, { method: 'DELETE' }, { private: true }); await loadPosts(0) }
  catch (cause) { error.value = cause instanceof Error ? cause.message : '撤下失败' }
  finally { busyId.value = '' }
}

async function toggle(post: Post, type: 'like' | 'favorite') {
  busyId.value = post.id
  const enabled = type === 'like' ? post.liked : post.favorited
  try {
    await request(`/community/posts/${post.id}/${type}`, { method: enabled ? 'DELETE' : 'POST' }, { private: true })
    if (type === 'like') { post.liked = !enabled; post.like_count += enabled ? -1 : 1 }
    else post.favorited = !enabled
    announce(type === 'like' ? (enabled ? '已取消点赞' : '已点赞') : (enabled ? '已取消收藏' : '已收藏，可在我的收藏中查看'))
    if (type === 'favorite' && enabled && activeTab.value === 'saved') await loadPosts(0)
  } catch (cause) { error.value = cause instanceof Error ? cause.message : '操作失败' }
  finally { busyId.value = '' }
}

async function showComments(post: Post) {
  expandedComments.value = expandedComments.value === post.id ? '' : post.id
  if (expandedComments.value !== post.id) return
  try {
    comments.value[post.id] = await request<Comment[]>(`/community/posts/${post.id}/comments`, {}, { private: true })
    await nextTick()
    document.getElementById(`comment-${post.id}`)?.focus()
  }
  catch (cause) { error.value = cause instanceof Error ? cause.message : '评论读取失败' }
}

async function addComment(post: Post) {
  const content = (commentDrafts.value[post.id] || '').trim()
  if (!content) return
  busyId.value = post.id
  try {
    await request(`/community/posts/${post.id}/comments`, { method: 'POST', body: JSON.stringify({ content }) }, { private: true })
    commentDrafts.value[post.id] = ''; comments.value[post.id] = await request<Comment[]>(`/community/posts/${post.id}/comments`, {}, { private: true })
    post.comment_count++; announce('评论已发送')
  } catch (cause) { error.value = cause instanceof Error ? cause.message : '评论发送失败' }
  finally { busyId.value = '' }
}

async function deleteComment(post: Post, comment: Comment) {
  try {
    await request(`/community/comments/${comment.id}`, { method: 'DELETE' }, { private: true })
    comments.value[post.id] = comments.value[post.id].filter(item => item.id !== comment.id); post.comment_count--
  } catch (cause) { error.value = cause instanceof Error ? cause.message : '评论删除失败' }
}

async function addToLibrary(post: Post) {
  busyId.value = post.id
  try {
    const result = await request<{ kind: string; id: string; title: string }>(`/community/posts/${post.id}/add-to-library`, { method: 'POST' }, { private: true })
    window.alert(`已添加「${result.title}」到个人${result.kind === 'work' ? '作品' : '素材'}库`)
    if (result.kind === 'work') await router.push({ name: 'works' })
    else await router.push({ name: 'library' })
  } catch (cause) { error.value = cause instanceof Error ? cause.message : '添加到个人库失败' }
  finally { busyId.value = '' }
}

async function downloadPost(post: Post) {
  try {
    const file = await request<Blob>(`/community/posts/${post.id}/download`, {}, { private: true, responseType: 'blob' })
    const href = URL.createObjectURL(file); const link = document.createElement('a'); link.href = href
    link.download = post.source_filename || `${post.title}.${post.work_kind === 'article' ? 'md' : 'json'}`; link.click()
    setTimeout(() => URL.revokeObjectURL(href), 30000)
  } catch (cause) { error.value = cause instanceof Error ? cause.message : '下载失败' }
}

async function openMessages(userId: string, displayName: string, username = displayName) {
  if (messageUser.value?.user_id !== userId) { messageRows.value = []; messageDraft.value = '' }
  activeTab.value = 'messages'; messageUser.value = { user_id: userId, display_name: displayName, username }
  await loadThread(userId, true)
  await loadContacts()
}

async function loadThread(userId: string, scrollToEnd: boolean) {
  const requestId = ++threadRequest
  const nearEnd = messageScroll.value
    ? messageScroll.value.scrollHeight - messageScroll.value.scrollTop - messageScroll.value.clientHeight < 100
    : true
  threadLoading.value = true
  try {
    const rows = await request<Message[]>(`/community/messages/${userId}`, {}, { private: true })
    if (requestId !== threadRequest || messageUser.value?.user_id !== userId) return
    messageRows.value = rows
    if (scrollToEnd || nearEnd) {
      await nextTick()
      messageScroll.value?.scrollTo({ top: messageScroll.value.scrollHeight, behavior: scrollToEnd ? 'auto' : 'smooth' })
    }
  } catch (cause) { if (requestId === threadRequest) error.value = cause instanceof Error ? cause.message : '私信读取失败' }
  finally { if (requestId === threadRequest) threadLoading.value = false }
}

async function sendMessage() {
  const target = messageUser.value; const content = messageDraft.value.trim()
  if (!target || !content || busyId.value) return
  busyId.value = 'message'
  try {
    await request(`/community/messages/${target.user_id}`, { method: 'POST', body: JSON.stringify({ content }) }, { private: true })
    messageDraft.value = ''; await loadThread(target.user_id, true)
    await loadContacts()
  } catch (cause) { error.value = cause instanceof Error ? cause.message : '私信发送失败' }
  finally { busyId.value = '' }
}

function formatDate(value: string) { return new Intl.DateTimeFormat('zh-CN', { dateStyle: 'short', timeStyle: 'short' }).format(new Date(value)) }
function initials(value: string) { return [...value.trim()].slice(0, 1).join('') || '创' }
onMounted(() => {
  void loadPosts(); void loadContacts()
  messageRefreshTimer = window.setInterval(() => {
    if (activeTab.value !== 'messages') return
    void loadContacts()
    if (messageUser.value) void loadThread(messageUser.value.user_id, false)
  }, 5000)
})
onBeforeUnmount(() => { window.clearTimeout(feedbackTimer); if (messageRefreshTimer !== undefined) window.clearInterval(messageRefreshTimer) })
</script>

<template>
  <div class="community-page">
    <Transition name="community-feedback"><div v-if="feedback" class="community-feedback" role="status"><span aria-hidden="true">✓</span>{{ feedback }}<button aria-label="关闭操作提示" @click="feedback = ''">×</button></div></Transition>
    <header class="community-heading"><div class="community-heading-copy"><p class="eyebrow">创作社区</p><h2 class="page-main-title">作品与素材广场</h2><p>分享近作，也聊聊创作中的发现。</p></div><div class="community-heading-actions"><span>共 {{ total }} 条分享</span><button class="btn-primary" @click="openPublish()"><span aria-hidden="true">＋</span> 发布到广场</button></div></header>
    <nav class="community-tabs" aria-label="广场内容"><button v-for="tab in tabs" :key="tab.id" :aria-pressed="activeTab === tab.id" @click="changeTab(tab.id)">{{ tab.label }}</button></nav>
    <p v-if="error" class="community-error" role="alert">{{ error }} <button @click="error = ''">关闭</button></p>

    <section v-if="activeTab !== 'messages'" class="community-feed" aria-live="polite">
      <div v-if="loading" class="community-state"><span class="community-spinner" aria-hidden="true"></span><p>正在整理广场内容…</p></div>
      <div v-else-if="!posts.length && !error" class="community-state community-empty-state"><span aria-hidden="true">✦</span><h3>这里还没有内容</h3><p>从自己的作品或素材库发布第一条分享。</p><button class="btn-primary" @click="openPublish()">发布到广场</button></div>
      <article v-for="post in posts" :key="post.id" class="community-card">
        <div class="community-card-heading"><div class="community-type-tags"><span class="community-kind">{{ post.kind === 'work' ? (post.work_kind === 'diagram' ? '知识图解' : post.work_kind === 'guide' ? '互动导读' : '文章作品') : '参考素材' }}</span><span class="community-access" :class="post.allow_download ? 'open' : ''">{{ post.allow_download ? '开放下载与加入' : '仅供浏览' }}</span></div><button v-if="post.author_id === auth.user?.id" class="btn-secondary community-edit-button" @click="openPublish(post)">编辑分享</button></div>
        <div class="community-byline"><div class="community-author"><span class="community-avatar">{{ initials(post.author_name) }}</span><span><strong>{{ post.author_name }}</strong><small>{{ formatDate(post.created_at) }}</small></span></div></div>
        <h3 class="community-post-title">{{ post.title }}</h3>
        <p v-if="post.description" class="community-description">{{ post.description }}</p>
        <details v-if="post.kind === 'work'" open class="community-work"><summary>查看作品内容</summary><pre>{{ post.content }}</pre></details>
        <template v-else-if="post.source_filename"><div class="community-material-meta"><span class="community-file-label">素材文件</span><strong>{{ post.source_filename }}</strong><a v-if="post.source_url" :href="post.source_url" target="_blank" rel="noopener noreferrer">查看来源 ↗</a></div><section v-if="post.content" class="community-material-panel"><header><strong>素材内容</strong><span>{{ post.content.length.toLocaleString() }} 字</span></header><div class="community-material-content">{{ post.content }}</div></section><p v-else class="community-no-content">这份素材暂时没有可展示的文字内容。</p></template>
        <div class="community-actions">
          <button class="btn-secondary" :aria-pressed="post.liked" :disabled="busyId === post.id" @click="toggle(post, 'like')"><svg class="community-action-icon" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M7 10v11H3V10h4Zm0 0 5-7c2 0 2 2 1 6h6a2 2 0 0 1 2 2l-2 8a2 2 0 0 1-2 2H7"/></svg>{{ post.liked ? '已点赞' : '点赞' }} · {{ post.like_count }}</button>
          <button class="btn-secondary" :aria-pressed="post.favorited" :disabled="busyId === post.id" @click="toggle(post, 'favorite')"><svg class="community-action-icon" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="m12 3 2.8 5.7 6.2.9-4.5 4.4 1.1 6.2-5.6-3-5.6 3 1.1-6.2L3 9.6l6.2-.9L12 3Z"/></svg>{{ post.favorited ? '已收藏' : '收藏' }}</button>
          <button class="btn-secondary" :aria-expanded="expandedComments === post.id" :aria-controls="`comments-${post.id}`" @click="showComments(post)"><svg class="community-action-icon" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M21 11a8 8 0 0 1-8 8H6l-3 3V11a8 8 0 0 1 8-8h2a8 8 0 0 1 8 8Z"/></svg>评论 · {{ post.comment_count }}</button>
          <button v-if="post.author_id !== auth.user?.id" class="btn-secondary" @click="openMessages(post.author_id, post.author_name)">私信作者</button>
          <button v-if="post.allow_download && post.author_id !== auth.user?.id" class="btn-primary" :disabled="busyId === post.id" @click="addToLibrary(post)"><svg class="community-action-icon" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M12 4v16M4 12h16"/></svg>添加到我的{{ post.kind === 'work' ? '作品' : '素材' }}库</button>
          <button v-if="post.allow_download && post.author_id !== auth.user?.id" class="btn-secondary" @click="downloadPost(post)"><svg class="community-action-icon" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v12m-5-5 5 5 5-5M4 16v5h16v-5"/></svg>下载</button>
          <button v-if="post.author_id === auth.user?.id" class="btn-danger" :disabled="busyId === post.id" @click="removePost(post)">撤下</button>
        </div>
        <section v-if="expandedComments === post.id" :id="`comments-${post.id}`" class="community-comments" :aria-label="post.title + '的评论'">
          <p v-if="!comments[post.id]?.length" class="community-empty">还没有评论，来写第一条。</p>
          <div v-for="comment in comments[post.id]" :key="comment.id" class="community-comment"><p><strong>{{ comment.author_name }}</strong><span>{{ formatDate(comment.created_at) }}</span></p><div>{{ comment.content }}</div><button v-if="comment.can_delete" @click="deleteComment(post, comment)">删除</button></div>
          <form class="community-comment-form" @submit.prevent="addComment(post)"><input :id="`comment-${post.id}`" v-model="commentDrafts[post.id]" aria-label="评论内容" maxlength="2000" placeholder="写下友善、具体的评论" /><button class="btn-primary" :disabled="busyId === post.id || !commentDrafts[post.id]?.trim()">发送</button></form>
        </section>
      </article>
      <nav v-if="total > pageSize" class="community-pagination" aria-label="广场分页"><button class="btn-secondary" :disabled="page === 0 || loading" @click="loadPosts(page - 1)">上一页</button><span>第 {{ page + 1 }} 页 · {{ total }} 条</span><button class="btn-secondary" :disabled="(page + 1) * pageSize >= total || loading" @click="loadPosts(page + 1)">下一页</button></nav>
    </section>

    <section v-else class="community-chat" aria-label="私信聊天">
      <aside class="community-chat-sidebar">
        <header class="community-chat-sidebar-heading"><div><h3>消息</h3><span>{{ contacts.length }} 个会话</span></div><button class="btn-secondary" aria-label="刷新会话" @click="loadContacts">↻</button></header>
        <label class="community-chat-search"><span aria-hidden="true">⌕</span><input v-model="contactFilter" placeholder="搜索联系人" aria-label="搜索联系人" /></label>
        <div class="community-chat-list">
          <p v-if="!visibleContacts.length" class="community-chat-empty">{{ contacts.length ? '没有匹配的联系人。' : '还没有私信。去广场作品下点击“私信作者”，就能开始交流。' }}</p>
          <button v-for="contact in visibleContacts" :key="contact.user_id" class="community-contact" :class="messageUser?.user_id === contact.user_id ? 'selected' : ''" @click="openMessages(contact.user_id, contact.display_name, contact.username)">
            <span class="community-avatar">{{ initials(contact.display_name) }}</span><span class="community-contact-copy"><strong>{{ contact.display_name }}</strong><small>{{ contact.last_message }}</small></span><span class="community-contact-meta"><small>{{ formatDate(contact.created_at) }}</small><b v-if="contact.unread">{{ contact.unread }}</b></span>
          </button>
        </div>
      </aside>
      <section class="community-chat-panel">
        <header v-if="messageUser" class="community-chat-header"><span class="community-avatar">{{ initials(messageUser.display_name) }}</span><div><strong>{{ messageUser.display_name }}</strong><small>@{{ messageUser.username }} · CreatorMind 用户</small></div></header>
        <div v-if="messageUser" ref="messageScroll" class="community-chat-history" aria-live="polite" aria-relevant="additions text">
          <p v-if="!messageRows.length && !threadLoading" class="community-chat-empty">你与 {{ messageUser.display_name }} 的对话从这里开始。</p>
          <article v-for="message in messageRows" :key="message.id" class="community-bubble-row" :class="message.sender_id === auth.user?.id ? 'mine' : ''"><div class="community-bubble"><p>{{ message.content }}</p><small>{{ formatDate(message.created_at) }}</small></div></article>
          <p v-if="threadLoading && !messageRows.length" class="community-chat-empty">正在载入对话…</p>
        </div>
        <div v-else class="community-chat-placeholder"><span class="community-chat-placeholder-icon">✉</span><h3>选择一段对话</h3><p>从左侧打开会话，或到作品广场联系创作者。</p></div>
        <form v-if="messageUser" class="community-chat-composer" @submit.prevent="sendMessage"><textarea v-model="messageDraft" rows="2" maxlength="4000" placeholder="输入消息…（Enter 发送，Shift + Enter 换行）" aria-label="私信内容" @keydown.enter.exact="!$event.isComposing && ($event.preventDefault(), sendMessage())" /><button class="btn-primary" :disabled="busyId === 'message' || !messageDraft.trim()">{{ busyId === 'message' ? '发送中…' : '发送' }}</button></form>
      </section>
    </section>

    <dialog ref="publishDialog" class="community-dialog" aria-labelledby="publish-title" @close="showPublish = false" @click.self="showPublish = false">
      <form @submit.prevent="submitPost"><header><div><p class="eyebrow">分享给社区</p><h3 id="publish-title">{{ isEditing ? '编辑发布设置' : '发布作品或素材' }}</h3></div><button type="button" class="btn-secondary" @click="showPublish = false">关闭</button></header>
        <label v-if="!isEditing">发布类型<select v-model="publishKind" @change="selectedAsset = selectedItems[0]?.id ?? ''; formTitle = selectedItems[0]?.title ?? ''"><option value="work">我的作品</option><option value="material">我的素材</option></select></label>
        <label v-if="!isEditing">选择内容<select v-model="selectedAsset" @change="formTitle = selectedItems.find(item => item.id === selectedAsset)?.title ?? ''"><option v-for="item in selectedItems" :key="item.id" :value="item.id">{{ item.title || ('filename' in item ? item.filename : '') }}</option></select></label>
        <label>广场标题<input v-model="formTitle" maxlength="255" required placeholder="给分享内容起个标题" /></label>
        <label>分享说明<textarea v-model="formDescription" maxlength="2000" rows="4" placeholder="介绍创作背景、使用方式或想交流的问题" /></label>
        <label class="community-permission"><input v-model="allowDownload" type="checkbox" />允许其他用户下载或添加到个人库</label>
        <p class="community-permission-note">关闭后，其他用户仍可浏览内容、评论和收藏，但不能下载或复制到个人库。</p>
        <p v-if="!isEditing && !selectedItems.length" class="community-error">{{ publishKind === 'material' ? '没有可发布的已就绪素材；请等待素材索引完成。' : '当前没有可发布作品，请先在作品库保存内容。' }}</p>
        <p v-if="error" class="community-error" role="alert">{{ error }}</p><footer><button type="button" class="btn-secondary" @click="showPublish = false">取消</button><button class="btn-primary" :disabled="!!busyId || (!isEditing && !selectedAsset)">{{ busyId ? '正在保存…' : isEditing ? '保存设置' : '发布到广场' }}</button></footer>
      </form>
    </dialog>
  </div>
</template>

<style scoped>
.community-chat-header > div { min-width:0; overflow-wrap:anywhere; }
.community-chat-history { min-width:0; }
.community-bubble { min-width:0; }
.community-chat-composer textarea { min-width:0; }
.community-chat { display:grid; grid-template-columns:minmax(15rem, .36fr) minmax(0, 1fr); min-height:min(70vh, 760px); overflow:hidden; border:1px solid #d5e0d3; border-radius:.8rem; background:#fff; box-shadow:0 12px 32px #173a2c0d; }.community-chat-sidebar { display:flex; min-width:0; flex-direction:column; border-right:1px solid #e1e9df; background:#fbfcfa; }.community-chat-sidebar-heading { display:flex; justify-content:space-between; align-items:center; padding:1rem 1.1rem .75rem; }.community-chat-sidebar-heading h3 { margin:0; font-size:1.15rem; }.community-chat-sidebar-heading span { color:#8a968d; font-size:.82rem; }.community-chat-sidebar-heading .btn-secondary { padding:.3rem .6rem; font-size:1.2rem; }.community-chat-search { display:flex; align-items:center; gap:.5rem; margin:.2rem .8rem .75rem; padding:.45rem .7rem; border:1px solid #dce5da; border-radius:.5rem; background:#fff; color:#78917d; }.community-chat-search input { min-width:0; width:100%; border:0; outline:0; color:#28483a; background:transparent; }.community-chat-list { overflow-y:auto; }.community-chat-empty { max-width:26rem; margin:auto; padding:2rem 1.25rem; color:#839188; text-align:center; line-height:1.7; }.community-contact { display:grid; width:100%; grid-template-columns:auto minmax(0,1fr) auto; align-items:center; gap:.7rem; padding:.8rem .9rem; border-top:1px solid #edf1eb; text-align:left; transition:background .16s ease; }.community-contact:hover,.community-contact.selected { background:#eff5ed; }.community-avatar { display:grid; width:2.55rem; height:2.55rem; flex:0 0 auto; place-items:center; border:1px solid #cbdcc9; border-radius:50%; background:#e8f1e6; color:#456d51; font-weight:700; }.community-contact-copy,.community-contact-meta { display:grid; min-width:0; gap:.22rem; }.community-contact-copy strong { overflow:hidden; color:#2e4c3b; text-overflow:ellipsis; white-space:nowrap; }.community-contact-copy small { overflow:hidden; color:#839087; text-overflow:ellipsis; white-space:nowrap; }.community-contact-meta { justify-items:end; }.community-contact-meta small { color:#9aa49c; font-size:.72rem; white-space:nowrap; }.community-contact-meta b { min-width:1.25rem; padding:.05rem .35rem; border-radius:1rem; background:#5f8969; color:#fff; font-size:.72rem; text-align:center; }.community-chat-panel { display:grid; min-width:0; grid-template-rows:auto minmax(0,1fr) auto; background:linear-gradient(#fff,#fbfcfa); }.community-chat-header { display:flex; align-items:center; gap:.75rem; padding:.85rem 1.2rem; border-bottom:1px solid #e3eae1; }.community-chat-header > div { display:grid; gap:.18rem; }.community-chat-header strong { color:#294638; }.community-chat-header small { color:#8b978e; }.community-chat-history { display:flex; flex-direction:column; gap:.55rem; overflow-y:auto; padding:1.2rem; background-image:radial-gradient(#dfe8dc 0.55px,transparent .55px); background-size:16px 16px; }.community-bubble-row { display:flex; justify-content:flex-start; }.community-bubble-row.mine { justify-content:flex-end; }.community-bubble { max-width:min(75%, 38rem); padding:.6rem .8rem .38rem; border:1px solid #e1e9df; border-radius:.85rem .85rem .85rem .2rem; background:#fff; box-shadow:0 2px 7px #223e3008; }.community-bubble-row.mine .community-bubble { border-color:#d5e7d8; border-radius:.85rem .85rem .2rem .85rem; background:#e7f2e8; }.community-bubble p { margin:0; white-space:pre-wrap; overflow-wrap:anywhere; line-height:1.55; }.community-bubble small { display:block; margin-top:.25rem; color:#8a978c; font-size:.7rem; text-align:right; }.community-chat-composer { display:flex; align-items:end; gap:.65rem; padding:.75rem 1rem; border-top:1px solid #e1e9df; background:#fff; }.community-chat-composer textarea { min-height:2.7rem; max-height:8rem; resize:vertical; flex:1; border:1px solid #d5e1d3; border-radius:.65rem; padding:.65rem .8rem; color:#254436; outline-color:#7ca787; }.community-chat-composer .btn-primary { min-width:4.5rem; }.community-chat-placeholder { display:grid; align-content:center; justify-items:center; padding:2rem; text-align:center; color:#7f8d83; }.community-chat-placeholder h3 { margin:.8rem 0 .3rem; color:#365845; }.community-chat-placeholder p { margin:0; }.community-chat-placeholder-icon { display:grid; width:4rem; height:4rem; place-items:center; border-radius:50%; background:#edf4e9; color:#63866b; font-size:1.8rem; }@media(max-width:700px) { .community-chat { grid-template-columns:1fr; min-height:75vh; }.community-chat-sidebar { max-height:15rem; border-right:0; border-bottom:1px solid #e1e9df; }.community-chat-list { max-height:9rem; }.community-chat-history { min-height:15rem; }.community-bubble { max-width:88%; } }
.community-material-content { padding:.9rem 1rem; border:1px solid #e2e9df; border-radius:.55rem; background:#fbfcf9; color:#385441; line-height:1.8; white-space:pre-wrap; overflow-wrap:anywhere; }
.community-heading { align-items:center; padding:1.5rem 1.7rem; border:1px solid #dbe6d8; border-radius:.9rem; background:linear-gradient(120deg,#f0f5ec 0%,#fbfcf9 72%); }.community-heading-copy h2 { margin:.3rem 0 .4rem; color:#203e32; font-size:clamp(1.65rem,2.5vw,2.2rem); letter-spacing:-.025em; }.community-heading-copy > p:last-child { color:#6f8174; font-size:1rem; }.community-heading-actions { display:grid; justify-items:end; gap:.55rem; }.community-heading-actions > span { color:#7c8d80; font-size:.85rem; }.community-heading-actions .btn-primary { display:flex; align-items:center; gap:.45rem; padding:.78rem 1.05rem; box-shadow:0 4px 12px #21483c22; }.community-heading-actions .btn-primary span { font-size:1.2rem; line-height:1; }.community-tabs { gap:.45rem; padding:.25rem; }.community-tabs button { min-height:2.65rem; padding:.55rem .95rem; border-color:transparent; border-radius:999px; font-size:.94rem; transition:background .16s ease,color .16s ease,border-color .16s ease; }.community-tabs button:hover:not([aria-pressed=true]) { border-color:#dbe5d9; background:#f5f8f3; }.community-feed { gap:1.1rem; }.community-card { padding:clamp(1.15rem,2.2vw,1.75rem); border-color:#dce6d9; border-radius:.85rem; box-shadow:0 8px 24px #2441370a; }.community-card-heading { display:flex; justify-content:space-between; align-items:center; gap:1rem; }.community-type-tags { display:flex; flex-wrap:wrap; align-items:center; gap:.5rem; }.community-kind,.community-access { display:inline-flex; align-items:center; min-height:1.7rem; padding:.18rem .62rem; border-radius:999px; background:#edf3e9; color:#42694d; font-size:.8rem; font-weight:650; }.community-access { background:#f2f3ef; color:#6c786d; font-weight:500; }.community-access.open { background:#e5f2e8; color:#3d7650; }.community-edit-button { padding:.45rem .72rem; font-size:.84rem; }.community-post-title { margin:.7rem 0 .8rem!important; color:#203d30; font-size:clamp(1.25rem,2vw,1.65rem)!important; line-height:1.4; }.community-byline { display:flex; align-items:center; margin-bottom:1rem; }.community-author { display:flex; align-items:center; gap:.6rem; margin:0; color:#405e49; font-size:.9rem; }.community-author > span:last-child { display:grid; gap:.16rem; }.community-author strong { font-weight:650; }.community-author small { color:#89968b; font-size:.78rem; }.community-author .community-avatar { width:2.15rem; height:2.15rem; font-size:.9rem; }.community-description { margin:.7rem 0 1rem; color:#52695a; line-height:1.8; white-space:pre-wrap; }.community-material-meta { display:flex; flex-wrap:wrap; align-items:center; gap:.55rem; margin:1rem 0 .75rem; padding:.72rem .85rem; border:1px solid #e3eae0; border-radius:.55rem; background:#f8faf6; }.community-file-label { color:#879489; font-size:.82rem; }.community-material-meta strong { color:#3b5845; font-size:.9rem; font-weight:600; }.community-material-meta a { margin-left:auto; color:#477655; font-size:.85rem; text-decoration:underline; text-underline-offset:3px; }.community-material-panel { overflow:hidden; border:1px solid #dfe8dc; border-radius:.65rem; background:#fff; }.community-material-panel > header { display:flex; justify-content:space-between; align-items:center; padding:.7rem .9rem; border-bottom:1px solid #e8eee6; background:#f7f9f5; }.community-material-panel > header strong { color:#3b5e45; font-size:.9rem; }.community-material-panel > header span { color:#91a095; font-size:.77rem; }.community-material-content { padding:1rem 1.1rem; border:0; border-radius:0; background:#fff; color:#3e5043; font-size:.97rem; line-height:1.9; white-space:pre-wrap; overflow-wrap:anywhere; }.community-no-content { padding:1rem; color:#829087; background:#f8faf6; border-radius:.5rem; }.community-actions { display:flex; flex-wrap:wrap; align-items:center; gap:.5rem; margin-top:1rem; padding-top:1rem; border-top:1px solid #edf1eb; }.community-actions button { min-height:2.4rem; padding:.52rem .78rem; border-radius:.5rem; font-size:.88rem; }.community-actions .btn-primary { box-shadow:0 3px 9px #21483c1a; }.community-state { display:grid; justify-items:center; padding:3.4rem 1.5rem; color:#7d8d80; text-align:center; }.community-state > p { margin:.4rem 0 0; }.community-empty-state { border:1px dashed #d8e4d5; border-radius:.8rem; background:#fbfcfa; }.community-empty-state > span { display:grid; width:3.2rem; height:3.2rem; place-items:center; border-radius:50%; background:#eaf2e7; color:#66886d; font-size:1.45rem; }.community-empty-state h3 { margin:.8rem 0 .2rem; color:#3d5b45; font-size:1.15rem; }.community-empty-state .btn-primary { margin-top:1rem; }.community-spinner { width:1.6rem; height:1.6rem; border:2px solid #dce7d9; border-top-color:#527d5c; border-radius:50%; animation:community-spin .8s linear infinite; }@keyframes community-spin { to { transform:rotate(360deg); } }.community-comments { padding:1rem; border:1px solid #e4ebe1; border-radius:.6rem; background:#fbfcfa; }.community-comment-form input { min-height:2.7rem; padding:.65rem .8rem; }.community-error { border:1px solid #f1d5d0; }.community-pagination { padding:1rem; }.community-chat { min-height:min(72vh,800px); }.community-chat-header { min-height:4.2rem; }.community-chat-history { padding:1.4rem clamp(1rem,3vw,2.2rem); }.community-chat-composer { padding:1rem; }.community-chat-composer textarea { font:inherit; line-height:1.5; }
@media(max-width:650px) { .community-heading { align-items:start; padding:1.2rem; }.community-heading-actions { width:100%; justify-items:start; }.community-heading-actions > span { display:none; }.community-material-meta a { width:100%; margin-left:0; }.community-actions button { flex:1 1 auto; } }
.community-page { display:flex; min-width:0; flex-direction:column; gap:1rem; padding:clamp(1rem,2vw,1.5rem); }
.community-heading { display:flex; justify-content:space-between; gap:2rem; }
.community-heading-copy > .eyebrow { margin:0; color:#64836a; font-size:.78rem; font-weight:700; letter-spacing:.08em; text-transform:uppercase; }
.community-heading-copy > p:last-child { margin:0; }
.community-tabs { display:flex; flex-wrap:wrap; align-items:center; }
.community-tabs button { border:1px solid #d7e2d4; background:#fff; color:#496650; cursor:pointer; }
.community-tabs button[aria-pressed="true"] { border-color:#23483b; background:#23483b; color:#fff; }
.community-feed { display:flex; min-width:0; flex-direction:column; }
.community-card { width:100%; border:1px solid #dce6d9; background:#fff; }
.community-work { margin:1rem 0 0; border:1px solid #e1e9df; border-radius:.6rem; background:#fbfcfa; }
.community-work summary { padding:.8rem 1rem; color:#45694d; cursor:pointer; font-weight:650; }
.community-work pre { overflow:auto; margin:0; padding:1rem; border-top:1px solid #e5ece3; color:#384d3d; font:inherit; line-height:1.75; white-space:pre-wrap; overflow-wrap:anywhere; }
.community-comments { display:grid; gap:.8rem; margin-top:1rem; }
.community-comment { padding:.8rem; border:1px solid #e6ece4; border-radius:.55rem; background:#fff; }
.community-comment > p { display:flex; justify-content:space-between; gap:1rem; margin:0 0 .45rem; color:#496550; }
.community-comment > p span { color:#8a978d; font-size:.8rem; }
.community-comment-form { display:flex; gap:.55rem; }
.community-comment-form input { min-width:0; flex:1; border:1px solid #d7e2d4; border-radius:.5rem; }
.community-error { display:flex; justify-content:space-between; align-items:center; gap:1rem; margin:0; padding:.75rem 1rem; border:1px solid #f1d5d0; border-radius:.6rem; background:#fff5f3; color:#a14338; }
.community-error button { flex:0 0 auto; border:0; background:transparent; color:inherit; text-decoration:underline; cursor:pointer; }
.community-pagination { display:flex; justify-content:center; align-items:center; gap:1rem; }
.community-dialog { position:fixed; inset:0; box-sizing:border-box; width:min(42rem,calc(100vw - 2rem)); max-width:none; max-height:calc(100dvh - 2rem); margin:auto; padding:0; overflow:auto; border:1px solid #d7e2d4; border-radius:1rem; background:#fffefa; color:#263d30; box-shadow:0 24px 80px #12291f40; }
.community-dialog::backdrop { background:#15281f80; backdrop-filter:blur(3px); }
.community-dialog > form { display:grid; gap:1rem; padding:clamp(1.1rem,3vw,1.6rem); }
.community-dialog > form > header { display:flex; justify-content:space-between; align-items:flex-start; gap:1rem; padding-bottom:.9rem; border-bottom:1px solid #e5ebe2; }
.community-dialog > form > header .eyebrow { margin:0 0 .3rem; color:#64836a; font-size:.78rem; font-weight:700; }
.community-dialog h3 { margin:0; color:#203e32; font-size:1.35rem; }
.community-dialog > form > label:not(.community-permission) { display:grid; gap:.4rem; color:#405b47; font-size:.9rem; font-weight:650; }
.community-dialog input:not([type="checkbox"]),.community-dialog select,.community-dialog textarea { box-sizing:border-box; width:100%; min-height:2.8rem; padding:.65rem .75rem; border:1px solid #d5e0d2; border-radius:.55rem; background:#fff; color:#263d30; font:inherit; font-weight:400; }
.community-dialog textarea { min-height:6rem; resize:vertical; }
.community-dialog input:focus-visible,.community-dialog select:focus-visible,.community-dialog textarea:focus-visible { outline:3px solid #8bb99a80; outline-offset:1px; border-color:#5d8c6b; }
.community-dialog .community-permission { display:flex; align-items:center; gap:.55rem; color:#405b47; font-weight:600; }
.community-dialog .community-permission input { width:1.1rem; height:1.1rem; accent-color:#315b45; }
.community-permission-note { margin:-.65rem 0 0 1.65rem; color:#819084; font-size:.82rem; line-height:1.55; }
.community-dialog footer { display:flex; justify-content:flex-end; gap:.55rem; padding-top:.9rem; border-top:1px solid #e5ebe2; }
.community-dialog footer button { min-width:5rem; }
@media(max-width:700px) { .community-page { padding:.85rem; }.community-heading { display:grid; gap:1rem; padding:1.1rem; }.community-heading-actions { display:flex; width:100%; justify-content:space-between; align-items:center; }.community-heading-actions > span { display:block; }.community-card { padding:1rem; }.community-card-heading { align-items:flex-start; }.community-comment-form { flex-direction:column; }.community-dialog { width:calc(100vw - 1rem); max-height:calc(100dvh - 1rem); border-radius:.8rem; } }

/* Community feed follows the workspace paper and green palette. */
.community-page { max-width:1120px; margin-inline:auto; padding:0; gap:1.25rem; }
.community-heading { padding:1.8rem 2rem; border:1px solid #dce5dc; border-radius:1rem; background:linear-gradient(115deg,#edf3e9,#fafbf7); box-shadow:none; align-items:center; }
.community-heading h2 { margin:.35rem 0 .5rem; font-family:'Noto Serif SC','Songti SC',SimSun,serif; font-size:clamp(1.6rem,2.6vw,2rem); font-weight:600; }
.community-heading-actions { display:grid; justify-items:end; gap:.7rem; flex-shrink:0; }
.community-heading-actions > span { color:#7d8b80; font-size:.82rem; }
.community-tabs { gap:.25rem; padding:.35rem; border-bottom:1px solid #dce5dc; }
.community-tabs button { padding:.65rem 1rem; border:0; border-radius:.5rem; background:transparent; font-size:.9rem; }
.community-tabs button:hover { background:#edf3e9; }
.community-tabs button[aria-pressed="true"] { background:#23483b; color:#fff; }
.community-feed { gap:1.25rem; max-width:880px; width:100%; margin-inline:auto; }
.community-card { box-sizing:border-box; padding:1.5rem 1.75rem; border-radius:.85rem; box-shadow:0 3px 16px #23483b05; display:flex; flex-direction:column; }
.community-card-heading { order:0; display:flex; justify-content:space-between; align-items:center; gap:.75rem; margin-bottom:.9rem; }
.community-byline { margin:0 0 .65rem; }
.community-author .community-avatar { width:2.65rem; height:2.65rem; border-radius:.8rem; background:#edf3e8; border:1px solid #dce6d8; color:#486d52; }
.community-author strong { color:#315e49; }
.community-post-title { margin:.25rem 0 .5rem!important; font-size:1.25rem!important; line-height:1.55; }
.community-description { margin:.25rem 0 .8rem; font-size:.95rem; }
.community-type-tags { display:flex; flex-wrap:wrap; gap:.4rem; }
.community-kind,.community-access { min-height:0; padding:.2rem .5rem; font-size:.72rem; }
.community-edit-button { border:0; background:transparent; color:#758578; box-shadow:none; }
.community-work { background:#fafbf8; border-color:#e7ece4; }
.community-work pre { font-size:.95rem; line-height:1.9; max-height:32rem; }
.community-material-content { max-height:32rem; overflow:auto; font-size:.95rem; }
.community-material-panel > header { padding:.55rem .9rem; }
.community-actions { gap:.3rem; flex-wrap:wrap; padding-top:.75rem; }
.community-actions .btn-secondary,.community-actions .btn-danger { border:0; background:transparent; box-shadow:none; color:#6a7f70; padding:.45rem .65rem; }
.community-actions button[aria-pressed="true"] { background:#eaf3e8; color:#2d6947; }
.community-actions .btn-primary { margin-left:auto; padding:.45rem .8rem; font-size:.82rem; }
.community-actions .btn-danger { margin-left:auto; color:#987369; }
.community-comments { margin-top:.75rem; border:0; background:#f3f6f0; }
.community-comment { border:0; border-bottom:1px solid #e2e9df; border-radius:0; background:transparent; padding:.6rem 0; }
.community-chat-composer textarea { width:0; }
.community-bubble-row { min-width:0; width:100%; }
.community-bubble { box-sizing:border-box; }
@media(max-width:700px) {
 .community-page { gap:1rem; }.community-heading { padding:1.2rem; gap:1rem; }.community-heading-actions { display:flex; width:100%; justify-content:space-between; }
 .community-tabs { gap:.15rem; }.community-tabs button { padding:.55rem .7rem; font-size:.84rem; }
 .community-card { padding:1rem; }.community-feed { gap:.85rem; }.community-card-heading { margin-bottom:.65rem; }
 .community-actions .btn-primary { margin-left:0; }.community-post-title { font-size:1.1rem!important; }
}

.community-card { transition:border-color .2s ease,box-shadow .2s ease; }
.community-card:hover { border-color:#b9ceba; box-shadow:0 6px 24px #23483b09; }
.community-tabs button,.community-actions button { transition:background .18s ease,color .18s ease,transform .18s ease; }
.community-actions button:hover:not(:disabled) { background:#edf4e9; color:#315e49; transform:translateY(-2px); }
.community-actions button:active:not(:disabled) { transform:scale(.95); }
.community-actions button[aria-pressed="true"] { animation:community-pop .24s ease; }
.community-actions button:focus-visible,.community-tabs button:focus-visible { outline:2px solid #648a70; outline-offset:3px; }
.community-comments { animation:community-reveal .2s ease-out; }
.community-feedback { position:fixed; z-index:60; bottom:1.5rem; left:50%; transform:translateX(-50%); display:flex; align-items:center; gap:.7rem; max-width:calc(100vw - 2rem); box-sizing:border-box; padding:.85rem 1.1rem; border:1px solid #c9dcc9; border-radius:.8rem; color:#f7faf5; background:#244b3d; box-shadow:0 8px 30px #173a2c25; font-size:.9rem; }
.community-feedback > span { display:grid; place-items:center; width:1.4rem; height:1.4rem; border-radius:50%; background:#ffffff20; }
.community-feedback button { margin-left:.5rem; color:inherit; font-size:1.25rem; }
.community-feedback-enter-active,.community-feedback-leave-active { transition:opacity .18s,translate .18s; }
.community-feedback-enter-from,.community-feedback-leave-to { opacity:0; translate:0 12px; }
@keyframes community-pop { 50% { transform:scale(1.07); } }
@keyframes community-reveal { from { opacity:0; translate:0 -6px; } to { opacity:1; translate:0 0; } }
@media(prefers-reduced-motion:reduce) { .community-card,.community-actions button,.community-tabs button,.community-feedback { transition:none; }.community-comments,.community-actions button[aria-pressed="true"] { animation:none; }.community-actions button:hover:not(:disabled) { transform:none; } }

.community-page { font-size:1.0625rem; }
.community-heading-copy > p:last-child { font-size:1.0625rem; }
.community-heading-actions > span,.community-kind,.community-access,.community-author small,
.community-file-label,.community-material-meta a,.community-material-panel > header span,
.community-comment > p span,.community-permission-note,.community-chat-header small,
.community-chat-sidebar-heading span,.community-contact-meta small,.community-bubble small { font-size:.9375rem; color:#6c7c6e; }
.community-author,.community-material-meta strong,.community-material-panel > header strong,
.community-dialog > form > label:not(.community-permission),.community-contact-copy small { font-size:1rem; }
.community-author strong { font-size:1.0625rem; }
.community-post-title { font-size:1.5rem!important; line-height:1.5; }
.community-description,.community-material-content,.community-work pre,.community-comment > div,.community-bubble p { font-size:1.0625rem; line-height:1.85; }
.community-tabs { gap:.5rem; padding:.6rem 0; }
.community-tabs button { min-height:44px; padding:.65rem 1rem; font-size:1rem; border:1px solid #d8e2d4; background:#fff; border-radius:.65rem; }
.community-tabs button[aria-pressed="true"] { border-color:#23483b; box-shadow:0 3px 8px #23483b14; }
.community-actions { gap:.65rem; padding-top:1rem; }
.community-actions button,.community-edit-button { display:inline-flex; align-items:center; justify-content:center; gap:.45rem; min-height:44px; border-radius:.6rem; font-size:1rem; line-height:1.4; }
.community-actions .btn-secondary { padding:.65rem .85rem; border:1px solid #dbe5d7; background:#f7f9f4; color:#46624c; }
.community-actions button[aria-pressed="true"],.community-actions button[aria-expanded="true"] { border-color:#9abb9a; background:#e5f1e2; color:#2b603e; }
.community-actions .btn-primary { margin-left:0; padding:.65rem 1rem; border:1px solid #23483b; font-size:1rem; }
.community-actions .btn-primary:hover:not(:disabled) { background:#315f4b; color:#fff; }
.community-actions .btn-danger { margin-left:auto; padding:.65rem .85rem; border:1px solid #e4d2cb; color:#965c50; background:#fffaf7; }
.community-actions .btn-danger:hover:not(:disabled) { background:#fbeee8; color:#85483d; }
.community-edit-button { padding:.55rem .8rem; border:1px solid #dbe5d7; background:#f9fbf6; color:#537057; }
.community-action-icon { width:1.15rem; height:1.15rem; flex:0 0 auto; }
.community-actions button[aria-pressed="true"] .community-action-icon { fill:#9fc89755; }
.community-chat-composer textarea,.community-comment-form input { font-size:1rem; }
@media(max-width:700px) {
 .community-tabs { gap:.4rem; }.community-tabs button { padding:.6rem .8rem; font-size:1rem; }
 .community-post-title { font-size:1.35rem!important; }
 .community-actions button { flex:1 1 auto; }.community-actions .btn-primary { flex-basis:100%; }
 .community-actions .btn-danger { margin-left:0; }
 .community-card-heading { flex-wrap:wrap; }.community-material-meta a { margin-left:0; }
}
</style>
