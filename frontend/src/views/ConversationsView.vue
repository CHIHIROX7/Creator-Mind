
<script setup lang="ts">
import { nextTick, onBeforeUnmount, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api, request, type Source } from '@/api/client'
import ChatAttachments from '@/components/ChatAttachments.vue'
import AgentIcon from '@/components/AgentIcon.vue'
import ResearchResults from '@/components/ResearchResults.vue'
import SourcePreview from '@/components/SourcePreview.vue'
import SharedMaterialPicker from '@/components/SharedMaterialPicker.vue'
import MarkdownMessage from '@/components/MarkdownMessage.vue'
import { conversationsApi, type Conversation, type Message, type ChatRequest, type AgentRole } from '@/api/conversations'
import { useAuthStore } from '@/stores/auth'
import { useDraftsStore } from '@/stores/drafts'

const router = useRouter()
const route = useRoute()
const mode = ref<ChatRequest['mode']>('auto')
const sourceScope = ref('none')
const sharedCategory = ref('')
const sharedMode = ref<'all' | 'selected' | 'none'>('all')
const useWeb = ref(true)
const selectedSharedIds = ref<string[]>([])
const agentRole = ref<AgentRole>('auto')
const preferencesOpen = ref(false)
const historyOpen = ref(false)
const audience = ref('普通读者')
const tone = ref<'natural' | 'concise' | 'formal'>('natural')
const articleFormat = ref('科普文章')
const roles: { key: AgentRole; name: string; description: string }[] = [
  { key: 'auto', name: '自动协作', description: '按问题安排检索、写作与核查' },
  { key: 'editor', name: '选题编辑', description: '讨论角度、提纲与表达' },
  { key: 'researcher', name: '资料研究员', description: '从所选素材中寻找依据' },
  { key: 'writer', name: '执笔作者', description: '起草文章并交由流程核查' },
  { key: 'verifier', name: '事实核查员', description: '检索证据并核查具体表述' },
]
const toolLabels: Record<string, string> = { search_materials: '资料研究员 · 检索资料', write_draft: '执笔作者 · 起草正文', revise_draft: '执笔作者 · 修改草稿', verify_draft: '事实核查员 · 核查表述', respond_chat: '选题编辑 · 整理回复' }
function roleName(message: Message) {
  if (message.role === 'user') return '我'
  return roles.find(role => role.key === message.workflow_result?.agent_role)?.name || '创作回复'
}
function followUp(message: Message, role: AgentRole) {
  if (busy.value) return
  agentRole.value = role
  const task = role === 'writer' ? '请改写下面内容，保持原意：' : role === 'researcher' ? '请为下面内容查找资料和来源：' : '请核查下面内容的关键事实：'
  draft.value = task + '\n\n' + message.content.slice(0, 10000)
  void nextTick(() => document.getElementById('conversation-draft')?.focus())
}
const pickedSources = ref<string[]>([])
const attachmentPicker = ref<InstanceType<typeof ChatAttachments>>()
const attachedSources = ref<Source[]>([])
const attachmentsBlocked = ref(false)
function updateAttachments(items: Source[], blocked: boolean) { attachedSources.value = items; attachmentsBlocked.value = blocked }
function messageSources(message: Message) { return message.role === 'user' ? message.workflow_result?.request?.source_ids || [] : [] }
function sourceName(id: string) { return attachedSources.value.find(item => item.id === id)?.filename || sources.value.find(item => item.id === id)?.filename || '参考文件' }
const searchMode = ref<'keyword' | 'semantic'>('keyword')
const sources = ref<Source[]>([])
const preview = ref<Source | null>(null)
const notice = ref('')
const memoryOpen = ref(false)
const memoryLoading = ref(false)
const memoryError = ref('')
const memory = ref<Awaited<ReturnType<typeof conversationsApi.memory>> | null>(null)
let pendingRequest: { conversationId: string; body: ChatRequest } | null = null
const auth = useAuthStore()
const drafts = useDraftsStore()
const pageEpoch = auth.authEpoch
const userId = auth.user!.id
let alive = true
const isCurrent = () => alive && auth.authenticated && auth.authEpoch === pageEpoch
const restored = ref(false)

const conversations = ref<Conversation[]>([])
const activeId = ref<string | null>(null)
const messages = ref<Message[]>([])
const draft = ref('')
const busy = ref(false)
const loading = ref(true)
const error = ref('')
const messageArea = ref<HTMLElement | null>(null)

const renameTarget = ref<Conversation | null>(null)
const renameTitle = ref('')
const deleteTarget = ref<Conversation | null>(null)
const actionBusy = ref(false)

let selectionVersion = 0

function errorMessage(err: unknown): string {
  const text = err instanceof Error ? err.message : '操作失败，请重试'
  return /API_KEY|后端|模型密钥|余额不足|模型配置/.test(text) ? '创作服务暂时不可用，请稍后重试。' : text
}

async function loadConversations() {
  loading.value = true
  error.value = ''

  try {
    const received = await conversationsApi.list()
    if (!isCurrent()) return
    conversations.value = received
    const target = drafts.chatTarget(userId)
    const accessible = target && received.some((item) => item.id === target)
    if (target && !accessible) drafts.takeChat(userId, target, false)
    if (received.length > 0) {
      await selectConversation(accessible ? target : received[0].id)
    }
  } catch (err) {
    if (isCurrent()) error.value = errorMessage(err)
  } finally {
    if (isCurrent()) loading.value = false
  }
}

async function selectConversation(id: string) {
  if (!isCurrent() || (activeId.value === id && messages.value.length > 0)) return

  const version = ++selectionVersion
  activeId.value = id
  attachedSources.value = []
  attachmentsBlocked.value = false
  agentRole.value = 'auto'
  audience.value = '普通读者'
  tone.value = 'natural'
  articleFormat.value = '科普文章'
  memory.value = null
  memoryOpen.value = false
  messages.value = []
  draft.value = ''
  error.value = ''

  try {
    const received = await conversationsApi.messages(id)

    if (!isCurrent() || version !== selectionVersion) return

    messages.value = received
    const saved = drafts.takeChat(userId, id, true)
    if (saved !== undefined) { draft.value = saved; restored.value = true }
    await scrollBottom()
  } catch (err) {
    if (version === selectionVersion) {
      if (isCurrent()) error.value = errorMessage(err)
    }
  }
}

async function scrollBottom() {
  await nextTick()

  if (messageArea.value) {
    messageArea.value.scrollTop = messageArea.value.scrollHeight
  }
}

async function addConversation() {
  if (busy.value || actionBusy.value) return

  busy.value = true
  error.value = ''

  try {
    const created = await conversationsApi.create()
    if (!isCurrent()) return
    conversations.value.unshift(created)
    await selectConversation(created.id)
  } catch (err) {
    if (isCurrent()) error.value = errorMessage(err)
  } finally {
    if (isCurrent()) busy.value = false
  }
}

function openRename(item: Conversation) {
  if (actionBusy.value) return

  deleteTarget.value = null
  renameTarget.value = item
  renameTitle.value = item.title
  error.value = ''
}

function closeRename() {
  if (actionBusy.value) return

  renameTarget.value = null
  renameTitle.value = ''
}

async function confirmRename() {
  if (!renameTarget.value || actionBusy.value) return

  const item = renameTarget.value
  const title = renameTitle.value.trim()

  if (!title) {
    error.value = '对话名称不能为空'
    return
  }

  if (title === item.title) {
    closeRename()
    return
  }

  actionBusy.value = true
  error.value = ''

  try {
    const updated = await conversationsApi.rename(item.id, title)
    if (!isCurrent()) return

    conversations.value = conversations.value.map((current) =>
      current.id === item.id ? updated : current
    )

    renameTarget.value = null
    renameTitle.value = ''
  } catch (err) {
    if (isCurrent()) error.value = errorMessage(err)
  } finally {
    if (isCurrent()) actionBusy.value = false
  }
}

function openDelete(item: Conversation) {
  if (actionBusy.value) return

  renameTarget.value = null
  deleteTarget.value = item
  error.value = ''
}

function closeDelete() {
  if (actionBusy.value) return

  deleteTarget.value = null
}

async function confirmDelete() {
  if (!deleteTarget.value || actionBusy.value) return

  const item = deleteTarget.value
  actionBusy.value = true
  error.value = ''

  try {
    await conversationsApi.remove(item.id)
    if (!isCurrent()) return

    conversations.value = conversations.value.filter(
      (current) => current.id !== item.id
    )

    if (activeId.value === item.id) {
      ++selectionVersion
      activeId.value = null
      messages.value = []
      draft.value = ''

      if (conversations.value.length > 0) {
        await selectConversation(conversations.value[0].id)
      }
    }

    if (!isCurrent()) return
    deleteTarget.value = null
  } catch (err) {
    if (isCurrent()) error.value = errorMessage(err)
  } finally {
    if (isCurrent()) actionBusy.value = false
  }
}

async function sendMessage(retry?: ChatRequest) {
  const text = retry?.content || draft.value.trim()
  if (!text || !activeId.value || busy.value || actionBusy.value) return
  if (!retry && (!audience.value.trim() || !articleFormat.value.trim())) {
    error.value = '请填写角色偏好中的目标读者和写作体裁。'
    preferencesOpen.value = true
    return
  }
  if (!retry && attachmentsBlocked.value) { error.value = '附件尚未就绪，请等待处理完成，或移除未就绪的附件。'; return }
  const scopedIds = sourceScope.value === 'picked' ? pickedSources.value : sourceScope.value && sourceScope.value !== 'none' ? [sourceScope.value] : []
  const attachmentIds = attachedSources.value.map(item => item.id)
  const id = activeId.value
  const version = selectionVersion
  const body: ChatRequest = retry || {
    request_id: crypto.randomUUID(), content: text, mode: mode.value,
    use_sources: sharedMode.value !== 'none' || attachmentIds.length > 0,
    source_ids: sharedMode.value === 'all' ? null : [...new Set([...selectedSharedIds.value.filter(id => sources.value.some(item => item.id === id)), ...attachmentIds])],
    search_mode: searchMode.value,
    use_web: useWeb.value,
    shared_categories: sharedMode.value === 'all' && sharedCategory.value ? [sharedCategory.value] : null,
      shared_material_ids: sharedMode.value === 'selected' ? selectedSharedIds.value.filter(id => !sources.value.some(item => item.id === id)) : null,
      include_shared: sharedMode.value !== 'none',
    agent_role: agentRole.value,
    agent_preferences: { audience: audience.value, tone: tone.value, format: articleFormat.value },
  }
  // Reuse the same identifier when the delivery result is unknown.
  if (!retry && pendingRequest?.conversationId === id &&
      JSON.stringify({ ...body, request_id: '' }) === JSON.stringify({ ...pendingRequest.body, request_id: '' })) {
    body.request_id = pendingRequest.body.request_id
  }
  pendingRequest = { conversationId: id, body }
  busy.value = true
  error.value = ''
  notice.value = ''
  try {
    const reply = await conversationsApi.chat(id, body)
    if (!isCurrent()) return
    if (activeId.value === id && version === selectionVersion) {
      for (const message of [reply.user_message, reply.assistant_message]) {
        if (!message) continue
        const index = messages.value.findIndex((item) => item.id === message.id)
        if (index >= 0) messages.value[index] = message
        else messages.value.push(message)
      }
      if (draft.value.trim() === text) draft.value = ''
      if (reply.status === 'failed') error.value = errorMessage(new Error(reply.error_message || '回复未完成，请点击消息下方重试。'))
      await scrollBottom()
    }
    pendingRequest = null
    const updated = conversations.value.find((item) => item.id === id)
    if (updated) {
      if (updated.title === '新对话') updated.title = text.slice(0, 40)
      updated.updated_at = new Date().toISOString()
      conversations.value = [updated, ...conversations.value.filter((item) => item.id !== id)]
    }
  } catch (err) {
    if (isCurrent() && version === selectionVersion) error.value = errorMessage(err)
  } finally {
    if (isCurrent()) busy.value = false
  }
}

function evidenceFor(message: Message) {
  return message.workflow_result?.result?.sources || message.workflow_result?.retrieved_sources || []
}

async function previewSource(id: string) {
  const version = selectionVersion
  try {
    const source = await request<Source>(`/sources/${id}`, {}, { private: true })
    if (isCurrent() && version === selectionVersion) preview.value = source
  } catch (err) { if (isCurrent() && version === selectionVersion) error.value = errorMessage(err) }
}

async function copyMessage(message: Message) {
  try {
    await navigator.clipboard.writeText(message.content)
    if (isCurrent()) notice.value = '已复制回复'
  } catch { if (isCurrent()) error.value = '复制失败，请手动选择文字复制。' }
}

function editArticle(message: Message) {
  if (!message.workflow_result?.draft) return
  if (drafts.creation && !window.confirm('编辑器中有未完成的草稿，是否用本次内容替换？')) return
  const title = message.workflow_result.intent_slots?.topic || '对话创作草稿'
  drafts.saveCreation(userId, title, {
    type: 'doc', content: message.content.split('\n').map((line) => ({
      type: 'paragraph', content: line ? [{ type: 'text', text: line }] : [],
    })),
  })
  void router.push({ name: 'creation' })
}

function useForWriting(message: Message) {
  mode.value = 'create_content'
  const found = evidenceFor(message)
  if (found.length) {
    pickedSources.value = [...new Set(found.map((item) => item.source_id))]
    sourceScope.value = 'picked'
  }
  draft.value = `请围绕“${messages.value.find((item) => item.request_id === message.request_id && item.role === 'user')?.content || '当前主题'}”写一篇文章。`
  void nextTick(() => document.getElementById('conversation-draft')?.focus())
}

function startPrompt(value: ChatRequest['mode'], text: string) {
  mode.value = value
  draft.value = text
  if (value === 'retrieve_material' || value === 'fact_check') sourceScope.value = ''
  void nextTick(() => document.getElementById('conversation-draft')?.focus())
}

async function loadSources() {
  try {
    let offset = 0
    while (isCurrent()) {
      const page = await api.listSources(100, offset)
      if (!isCurrent()) return
      sources.value.push(...page.filter((item) => item.status === 'ready' && item.kind === 'fact'))
      if (page.length < 100) break
      offset += page.length
    }
  } catch { /* Chat remains available when the material list cannot be loaded. */ }
}

async function loadMemory() {
  if (!activeId.value) return
  memoryLoading.value = true
  memoryError.value = ''
  try { memory.value = await conversationsApi.memory(activeId.value) }
  catch (err) { memoryError.value = errorMessage(err) }
  finally { memoryLoading.value = false }
}

async function deleteMemory(memoryId: string) {
  if (!activeId.value || !window.confirm('删除这条记忆后，助手将不再参考它。继续吗？')) return
  try {
    await conversationsApi.deleteLongTermMemory(activeId.value, memoryId)
    if (memory.value) memory.value.long_term_memories = memory.value.long_term_memories.filter((item) => item.id !== memoryId)
  } catch (err) { memoryError.value = errorMessage(err) }
}

async function clearMemories() {
  if (!window.confirm('删除当前账号保存的全部长期记忆？会话消息不会被删除。')) return
  try {
    await conversationsApi.clearLongTermMemory()
    if (memory.value) memory.value.long_term_memories = []
  } catch (err) { memoryError.value = errorMessage(err) }
}

async function clearSummary() {
  if (!activeId.value || !window.confirm('清除本会话摘要？历史消息和长期记忆会保留。')) return
  try {
    await conversationsApi.clearMemory(activeId.value)
    if (memory.value) memory.value.summary = null
  } catch (err) { memoryError.value = errorMessage(err) }
}

function handleKeydown(event: KeyboardEvent) {
  if (
    event.key === 'Enter' &&
    !event.shiftKey &&
    !event.isComposing
  ) {
    event.preventDefault()
    void sendMessage()
  }
}

const unsubscribe = auth.onPrivateReset((reason) => {
  if (auth.authEpoch !== pageEpoch) return
  if (reason !== 'logout' && activeId.value && draft.value) drafts.saveChat(userId, activeId.value, draft.value)
  ++selectionVersion
  preview.value = null
  sources.value = []
  pendingRequest = null
  attachedSources.value = []
  attachmentsBlocked.value = false
  notice.value = ''
  conversations.value = []
  messages.value = []
  activeId.value = null
  draft.value = ''
  renameTarget.value = null
  renameTitle.value = ''
  deleteTarget.value = null
  busy.value = false
  actionBusy.value = false
  loading.value = false
  error.value = ''
})

onBeforeUnmount(() => { alive = false; unsubscribe() })
onMounted(async () => {
  await Promise.all([loadConversations(), loadSources()])
  if (!isCurrent() || typeof route.query.source !== 'string') return
  const source = sources.value.find((item) => item.id === route.query.source)
  if (!source) { error.value = '这份素材尚不可检索，或当前账号无法访问。'; return }
  await addConversation()
  if (!isCurrent()) return
  sourceScope.value = source.id
  mode.value = 'chat'
  draft.value = `请根据“${source.title}”概括主要内容，并给出三个值得展开的写作角度。`
})
</script>

<template>
  <div class="conversation-workspace space-y-5">
    <div>
      <h2 class="page-main-title mt-1">
        创作对话
      </h2>
      <p class="mt-2 text-sm text-ink-500">
        从选题、资料到正文，在一条对话里接着处理。
      </p>
      <p v-if="restored" role="status" class="mt-2 text-sm text-brand-600">已恢复同账号的未提交输入。请先核对最新消息；此前发送结果不明时，不会自动重复发送。</p>
    </div>

    <div
      v-if="error"
      role="alert"
      class="rounded-xl border border-red-200 bg-red-50 p-3 text-sm text-red-700"
    >
      {{ error }}
      <button
        type="button"
        class="ml-3 underline"
        @click="error = ''"
      >
        关闭
      </button>
    </div>

    <div class="room-heading"><div><span class="room-rule" aria-hidden="true"></span><p>选题 · 资料 · 正文 · 核查</p></div><button type="button" class="history-toggle btn-secondary" :aria-expanded="historyOpen" @click="historyOpen = !historyOpen">{{ historyOpen ? '收起会话目录' : '会话目录' }}</button></div>
    <div class="conversation-shell panel grid min-h-[620px] overflow-hidden lg:grid-cols-[240px_minmax(0,1fr)]">
      <aside class="room-history" :class="{ 'is-open': historyOpen }">
        <button
          type="button"
          class="btn-primary w-full"
          aria-label="新建对话"
          :disabled="busy || actionBusy"
          @click="addConversation"
        >
          ＋ 新建对话
        </button>

        <div class="mt-5 text-sm font-semibold text-ink-500">
          历史对话（{{ conversations.length }}）
        </div>

        <div v-if="loading" class="mt-5 text-sm text-ink-400">
          正在加载…
        </div>

        <div
          v-else-if="!conversations.length"
          class="mt-5 text-sm leading-6 text-ink-400"
        >
          还没有对话，点击上方按钮创建。
        </div>

        <div v-else class="mt-3 space-y-2">
          <div
            v-for="item in conversations"
            :key="item.id"
            class="history-entry flex flex-wrap items-center gap-1 rounded-xl border px-3 py-3"
            :class="
              activeId === item.id
                ? 'border-brand-300 bg-brand-50'
                : 'border-transparent hover:bg-white'
            "
          >
            <button
              type="button"
              class="min-w-0 flex-1 text-left"
              @click="selectConversation(item.id)"
            >
              <span class="block truncate text-sm font-medium text-ink-900">
                {{ item.title }}
              </span>
              <span class="block text-sm text-ink-400">
                {{ new Date(item.updated_at).toLocaleString('zh-CN') }}
              </span>
            </button>

            <button
              type="button"
              class="rounded px-1 text-sm text-ink-500 hover:bg-white"
              :aria-label="`重命名${item.title}`"
              title="重命名"
              :disabled="actionBusy"
              @click="openRename(item)"
            >
              改
            </button>

            <button
              type="button"
              class="rounded px-1 text-sm text-red-500 hover:bg-red-50"
              :aria-label="`删除${item.title}`"
              title="删除"
              :disabled="actionBusy"
              @click="openDelete(item)"
            >
              删
            </button>
          </div>
        </div>
      </aside>

      <section class="room-main flex min-h-[620px] min-w-0 flex-col">
        <template v-if="activeId">
          <div class="room-title border-b border-ink-100 px-5 py-4 text-sm font-semibold text-ink-900">
            <div class="flex flex-wrap items-center justify-between gap-3">
              <div class="min-w-0"><p class="room-title-label">当前讨论</p><h3 class="truncate">{{ conversations.find((item) => item.id === activeId)?.title || '对话' }}</h3></div>
              <button type="button" class="text-sm font-medium text-brand-700 hover:underline" @click="memoryOpen = !memoryOpen; memoryOpen && !memory && loadMemory()">{{ memoryOpen ? '收起记忆' : '管理记忆' }}</button>
            </div>
          </div>
          <section v-if="memoryOpen" class="border-b border-ink-100 bg-brand-50/50 px-5 py-4" aria-label="对话记忆">
            <div class="flex flex-wrap items-center justify-between gap-2">
              <h3 class="font-semibold text-ink-900">对话记忆</h3>
              <button v-if="memory?.long_term_memories.length" type="button" class="text-sm text-rose-700 hover:underline" @click="clearMemories">清空全部</button>
              <button v-if="memory?.summary" type="button" class="text-sm text-ink-600 hover:underline" @click="clearSummary">清除本会话摘要</button>
            </div>
            <p v-if="memoryLoading" role="status" class="mt-2 text-sm text-ink-500">正在读取记忆…</p>
            <p v-else-if="memoryError" role="alert" class="mt-2 text-sm text-rose-700">{{ memoryError }}</p>
            <template v-else-if="memory">
              <p v-if="memory.summary" class="mt-3 text-sm leading-6 text-ink-600">{{ memory.summary.summary }}</p>
              <ul v-if="memory.long_term_memories.length" class="mt-3 space-y-2">
                <li v-for="item in memory.long_term_memories" :key="item.id" class="flex items-start justify-between gap-3 rounded-xl border border-brand-100 bg-white px-3 py-2 text-sm">
                  <span><span class="mr-2 text-sm text-brand-700">{{ item.memory_type === 'preference' ? '偏好' : item.memory_type === 'constraint' ? '约束' : '事实' }}</span>{{ item.content }}</span>
                  <button type="button" class="shrink-0 text-sm text-rose-700 hover:underline" @click="deleteMemory(item.id)">删除</button>
                </li>
              </ul>
              <p v-else class="mt-2 text-sm text-ink-500">目前没有长期记忆。用户明确表达的偏好或要求可能会被保存。</p>
            </template>
          </section>

          <div class="room-team">            <fieldset class="agent-team" :disabled="busy">
              <legend>协作席位 <span>选择本轮负责人</span></legend>
              <div class="agent-choices"><button v-for="(role, index) in roles" :key="role.key" type="button" :aria-pressed="agentRole === role.key" @click="agentRole = role.key"><AgentIcon :role="role.key" class="seat-icon" /><span class="seat-number" aria-hidden="true">{{ String(index + 1).padStart(2, '0') }}</span>{{ role.name }}<span class="seat-indicator" aria-hidden="true"></span></button></div>
              <p>{{ roles.find(role => role.key === agentRole)?.description }}</p>
              <p v-if="['researcher', 'verifier'].includes(agentRole) && sharedMode === 'none'" role="status">当前未使用素材库资料<span v-if="useWeb">，仍会尝试联网检索</span>；只有取得可回查的证据才能核实事实。</p>
              <button type="button" class="text-brand-700 underline" :aria-expanded="preferencesOpen" @click="preferencesOpen = !preferencesOpen">{{ preferencesOpen ? '收起角色偏好' : '设置角色偏好' }}</button>
              <div v-if="preferencesOpen" class="agent-preferences">
                <label>目标读者<input v-model="audience" required maxlength="100" /></label>
                <label>表达语气<select v-model="tone"><option value="natural">自然清楚</option><option value="concise">简洁直接</option><option value="formal">正式严谨</option></select></label>
                <label>写作体裁<input v-model="articleFormat" required maxlength="100" /></label>
                <p>偏好影响本轮表达和起草；研究、核查始终以所选资料为依据。</p>
              </div>
            </fieldset>
          </div>
          <div
            ref="messageArea"
            class="room-messages flex-1 space-y-6 overflow-y-auto px-5 py-6"
          >
            <div v-if="!messages.length && !busy" class="room-empty">
              <span class="empty-monogram" aria-hidden="true">议</span>
              <h3>把想法放到桌上。</h3>
              <p>先说说你想写什么。可以请编辑梳理选题，<br class="hidden sm:block" />也可以带着资料，请研究员找依据。</p>
              <span class="empty-footnote">选好席位，在下方开始这轮讨论。</span>
            </div>

            <div
              v-for="message in messages"
              :key="message.id"
              class="flex"
              :class="
                message.role === 'user'
                  ? 'justify-end'
                  : 'justify-start'
              "
            >
              <div
                class="message-bubble min-w-0 max-w-[96%] rounded-2xl px-4 py-3 sm:max-w-[90%]"
                :class="
                  message.role === 'user'
                    ? 'bubble-user text-ink-900'
                    : 'bubble-team text-ink-800'
                "
              >
                <p class="message-speaker mb-3 text-sm">
                  <span class="speaker-avatar" aria-hidden="true"><span v-if="message.role === 'user'">我</span><AgentIcon v-else :role="message.workflow_result?.agent_role || 'auto'" class="h-5 w-5" /></span>{{ roleName(message) }}
                </p>

                <MarkdownMessage v-if="message.role === 'assistant'" class="message-prose" :content="message.content" />
                <p v-else class="message-prose whitespace-pre-wrap break-words text-sm">
                  {{ message.content }}
                </p>

                <div v-if="messageSources(message).length" class="mt-3 flex flex-wrap gap-2"><button v-for="id in messageSources(message)" :key="id" type="button" class="rounded border border-brand-200 bg-white px-3 py-2 text-sm text-brand-800" @click="previewSource(id)">参考文件 · {{ sourceName(id) }}</button></div>
                <template v-if="message.role === 'assistant'">
                  <p v-for="warning in message.workflow_result?.retrieval_warnings || []" :key="warning" role="status" class="my-3 rounded-lg bg-amber-50 p-3 text-sm text-amber-900">{{ warning }}</p>
                  <details v-if="message.workflow_result?.search_queries?.length" class="agent-record"><summary>本轮检索词与来源范围</summary><p class="mt-2 text-base">{{ message.workflow_result.use_web ? '已尝试素材库与联网联合检索' : '素材库检索' }}，仅使用本轮取得的资料作为依据。</p><ul class="mt-2 list-disc pl-5"><li v-for="query in message.workflow_result.search_queries" :key="query">{{ query }}</li></ul></details>
                  <details v-if="message.workflow_result?.activity?.length" class="agent-record">
                    <summary>本轮协作记录（{{ message.workflow_result.activity.length }} 项）</summary>
                    <ol><li v-for="(step, index) in message.workflow_result.activity" :key="index"><span>{{ toolLabels[step.tool] || step.tool }}</span> · {{ step.status === 'completed' ? '已完成' : step.status === 'failed' ? '未完成' : '未确认' }}</li></ol>
                  </details>
                  <div class="message-actions mt-4 flex flex-wrap gap-2 text-sm text-brand-700">
                    <button type="button" :disabled="busy" @click="followUp(message, 'writer')">请作者改写</button>
                    <button type="button" :disabled="busy" @click="followUp(message, 'researcher')">请研究员补充来源</button>
                    <button type="button" :disabled="busy" @click="followUp(message, 'verifier')">请核查员检查</button>
                    <button type="button" @click="copyMessage(message)">复制回复</button>
                    <button v-if="message.workflow_result?.draft" type="button" @click="editArticle(message)">带到文章编辑器</button>
                    <button v-if="message.workflow_result?.intent === 'retrieve_material' && evidenceFor(message).length" type="button" @click="useForWriting(message)">用这些资料写作</button>
                  </div>
                  <details v-if="evidenceFor(message).length || message.workflow_result?.result?.verification" class="mt-4">
                    <summary class="cursor-pointer text-sm text-brand-700">查看资料与核查结果</summary>
                    <ResearchResults class="mt-3" :sources="evidenceFor(message)" :verification="message.workflow_result?.result?.verification" />
                    <div class="mt-3 flex flex-wrap gap-2">
                      <button v-for="source in evidenceFor(message).filter((item, i, all) => all.findIndex((other) => other.source_id === item.source_id) === i)" :key="source.source_id" type="button" class="rounded border bg-white px-2 py-1 text-sm" @click="previewSource(source.source_id)">预览全文 · {{ source.title }}</button>
                    </div>
                  </details>
                </template>
                <div v-if="message.role === 'user' && message.workflow_result?.status === 'failed'" class="mt-2 text-sm text-red-700">
                  <p>{{ errorMessage(new Error(message.workflow_result.error_message || '这次回复未完成')) }}</p>
                  <button v-if="message.workflow_result.request" type="button" class="mt-1 underline" :disabled="busy" @click="sendMessage(message.workflow_result!.request)">重试这条消息</button>
                </div>
                <p class="mt-1 text-right text-sm opacity-50">
                  {{ new Date(message.created_at).toLocaleString('zh-CN') }}
                </p>
              </div>
            </div>
            <div v-if="busy && pendingRequest?.conversationId === activeId" class="ml-auto max-w-[90%] rounded-2xl bg-brand-100 px-4 py-3"><p class="text-sm text-brand-800">我 · 发送中</p><p class="whitespace-pre-wrap break-words text-sm">{{ pendingRequest.body.content }}</p></div>
            <p v-if="busy" role="status" class="animate-pulse text-sm text-brand-700">正在处理这一轮，完成后显示回复与协作记录…</p>
          </div>

          <button v-if="messages.length" type="button" class="self-center rounded-full border border-brand-200 bg-white px-4 py-2 text-brand-800" @click="scrollBottom">回到最新消息</button>
          <form
            class="room-composer border-t border-ink-100 p-4"
            @submit.prevent="sendMessage()"
          >
            <div v-if="!messages.length" class="mb-4 flex flex-wrap gap-2">
              <button type="button" class="rounded-full border px-3 py-2 text-sm" @click="startPrompt('chat', '列出三个可以展开写作的选题，并说明各自适合查找什么资料')">拟三个选题</button>
              <button type="button" class="rounded-full border px-3 py-2 text-sm" @click="startPrompt('retrieve_material', '查找关于')">查找资料</button>
              <button type="button" class="rounded-full border px-3 py-2 text-sm" @click="startPrompt('create_content', '请写一篇关于')">写一篇文章</button>
              <button type="button" class="rounded-full border px-3 py-2 text-sm" @click="startPrompt('fact_check', '请核查：')">核查表述</button>
            </div>
            <ChatAttachments ref="attachmentPicker" hide-trigger :key="activeId" :disabled="busy || actionBusy" @change="updateAttachments" @preview="preview = $event" />
            <details class="source-settings">
              <summary>资料与处理设置 <span>{{ useWeb ? '联网＋' : '' }}{{ sharedMode === 'all' ? '全部素材' : sharedMode === 'selected' ? `已选 ${selectedSharedIds.length} 份素材` : '不使用素材库' }}</span></summary>
            <div class="mb-3 grid gap-2 sm:grid-cols-2">
              <label v-if="agentRole === 'auto'" class="text-sm text-ink-500">处理方式
                <select v-model="mode" aria-label="处理方式" class="mt-1 w-full rounded-lg border bg-white p-2 text-sm" :disabled="busy">
                  <option value="auto">自动识别</option><option value="chat">聊想法</option><option value="retrieve_material">查找资料</option><option value="create_content">生成文章</option><option value="fact_check">事实核查</option>
                </select>
              </label>

            </div>
            <label class="mb-3 flex items-center gap-2 text-base"><input v-model="useWeb" type="checkbox" :disabled="busy" />联网搜索补充资料</label>
            <p class="mb-3 text-sm text-ink-500">联网会发送问题或检索词，不上传整篇素材。结果展示来源链接；摘要不等于网页全文。</p>
            <label class="block text-sm text-ink-700">参考素材范围<select v-model="sharedMode" class="field mt-2" :disabled="busy"><option value="all">全部可用素材</option><option value="selected">选择素材</option><option value="none">不使用素材</option></select></label>

            <SharedMaterialPicker :personal="sources" v-if="sharedMode === 'selected'" v-model="selectedSharedIds" :disabled="busy" />
            <p v-if="sharedMode === 'selected' && !selectedSharedIds.length" class="text-sm text-amber-800">请选择素材，或切换为全部可用素材。</p>
            <label v-if="sharedMode !== 'none'" class="mb-3 flex items-center gap-2 text-sm text-ink-500">检索方式
              <select v-model="searchMode" aria-label="检索方式" class="rounded border bg-white p-1"><option value="keyword">关键词检索</option><option value="semantic">语义检索</option></select>
            </label>
            </details>
            <label for="conversation-draft" class="sr-only">
              输入消息
            </label>

            <textarea
              id="conversation-draft"
              v-model="draft"
              rows="3"
              maxlength="12000"
              :placeholder="`发给${roles.find(role => role.key === agentRole)?.name || '协作团队'}：说说这一轮要处理的内容…`"
              class="w-full resize-y rounded-xl border border-ink-200 p-3 text-sm text-ink-900"
              @keydown="handleKeydown"
            ></textarea>

            <div class="mt-2 flex items-center justify-between gap-3">
              <span class="composer-hint text-sm text-ink-500">Enter 发送 · Shift+Enter 换行</span>

              <div class="composer-actions">
                <button type="button" class="btn-secondary" :disabled="!attachmentPicker?.canAdd" title="PDF、Markdown、TXT、图片；最多 5 个，每个 20 MiB" @click="attachmentPicker?.openPicker()">
                  <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" class="h-5 w-5"><path d="m8 13 7-7a3 3 0 0 1 4 4L9 20a5 5 0 0 1-7-7L13 2M6 15l9-9" stroke-linecap="round" stroke-linejoin="round"/></svg>
                  添加附件
                </button>
                <button type="submit" class="btn-primary" :disabled="busy || actionBusy || attachmentsBlocked || !draft.trim()">{{ busy ? '回复中…' : '发送' }}</button>
              </div>
            </div>
          </form>
        </template>

        <div
          v-else
          class="flex flex-1 items-center justify-center text-sm text-ink-400"
        >
          选择或新建一个对话
        </div>
      </section>
    </div>

    <p v-if="notice" role="status" class="text-sm text-brand-700">{{ notice }}</p>
    <SourcePreview v-if="preview" :key="preview.id" :source="preview" @close="preview = null" />

    <!-- 重命名对话窗口 -->
    <div
      v-if="renameTarget"
      class="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4"
      @click.self="closeRename"
    >
      <div
        role="dialog"
        aria-modal="true"
        aria-labelledby="rename-dialog-title"
        class="w-full max-w-md rounded-2xl bg-white p-6 shadow-xl"
      >
        <h3
          id="rename-dialog-title"
          class="text-lg font-semibold text-ink-950"
        >
          重命名对话
        </h3>

        <p class="mt-2 text-sm text-ink-500">
          请输入新的对话名称。
        </p>

        <form class="mt-5" @submit.prevent="confirmRename">
          <label
            for="rename-title"
            class="mb-2 block text-sm font-medium text-ink-800"
          >
            对话名称
          </label>

          <input
            id="rename-title"
            v-model="renameTitle"
            type="text"
            maxlength="200"
            autofocus
            class="w-full rounded-xl border border-ink-200 px-3 py-3 text-sm text-ink-900 outline-none focus:border-brand-500"
            placeholder="请输入对话名称"
          />

          <div class="mt-5 flex justify-end gap-3">
            <button
              type="button"
              class="rounded-xl border border-ink-200 px-4 py-2 text-sm text-ink-700"
              :disabled="actionBusy"
              @click="closeRename"
            >
              取消
            </button>

            <button
              type="submit"
              class="btn-primary"
              :disabled="actionBusy || !renameTitle.trim()"
            >
              {{ actionBusy ? '保存中…' : '保存修改' }}
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- 删除对话确认窗口 -->
    <div
      v-if="deleteTarget"
      class="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4"
      @click.self="closeDelete"
    >
      <div
        role="alertdialog"
        aria-modal="true"
        aria-labelledby="delete-dialog-title"
        aria-describedby="delete-dialog-description"
        class="w-full max-w-md rounded-2xl bg-white p-6 shadow-xl"
      >
        <h3
          id="delete-dialog-title"
          class="text-lg font-semibold text-red-700"
        >
          确认删除对话
        </h3>

        <p
          id="delete-dialog-description"
          class="mt-3 text-sm leading-7 text-ink-600"
        >
          确定删除
          <strong class="text-ink-900">
            “{{ deleteTarget.title }}”
          </strong>
          及其所有历史消息吗？
        </p>

        <p class="mt-2 text-sm font-medium text-red-600">
          此操作无法撤销。
        </p>

        <div class="mt-6 flex justify-end gap-3">
          <button
            type="button"
            class="rounded-xl border border-ink-200 px-4 py-2 text-sm text-ink-700"
            :disabled="actionBusy"
            @click="closeDelete"
          >
            取消
          </button>

          <button
            type="button"
            class="rounded-xl bg-red-600 px-4 py-2 text-sm font-semibold text-white hover:bg-red-700 disabled:opacity-50"
            :disabled="actionBusy"
            @click="confirmDelete"
          >
            {{ actionBusy ? '删除中…' : '确认删除' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.agent-team { margin-bottom: 1rem; padding: 1rem; border: 1px solid #d2dfd7; border-radius: 0.75rem; background: #f5f9f6; }
.agent-team legend { padding: 0 0.4rem; color: #315a45; font-weight: 600; }
.agent-choices { display: flex; flex-wrap: wrap; gap: 0.5rem; }
.agent-choices button { padding: 0.5rem 0.75rem; border: 1px solid #cbd9d1; border-radius: 0.5rem; background: white; font-size: 1.0625rem; transition: background-color 160ms ease; }
.agent-choices button[aria-pressed=true] { border-color: #237462; background: #d6efe8; color: #183f38; }
.agent-team > p { margin: 0.6rem 0; color: #64776a; font-size: 1.0625rem; }
.agent-preferences { display: grid; grid-template-columns: repeat(auto-fit,minmax(min(100%,12rem),1fr)); gap: 0.8rem; margin-top: 1rem; }
.agent-preferences label { display: grid; gap: 0.4rem; }
.agent-preferences input, .agent-preferences select { min-width: 0; width: 100%; padding: 0.5rem; border: 1px solid #cbd9d1; border-radius: 0.4rem; background: white; }
.agent-preferences p { grid-column: 1/-1; color: #64776a; font-size: 1.0625rem; }
.speaker-avatar { display: inline-grid; place-items: center; width: 2rem; height: 2rem; margin-right: 0.5rem; border: 1px solid #aac6b6; border-radius: 50%; color: #315a45; font-size: 1rem; }
.agent-record { margin-top: 1rem; border-top: 1px solid #cbd9d1; padding-top: 0.75rem; font-size: 1.0625rem; }
.agent-record summary { cursor: pointer; color: #315a45; }
.agent-record ol { display: grid; gap: 0.5rem; margin-top: 0.75rem; }

.composer-actions { display:flex; flex-wrap:wrap; justify-content:flex-end; gap:0.5rem; flex-shrink:0; }
.room-composer > div:last-child { flex-wrap:wrap; }
.room-heading { display:flex; justify-content:space-between; align-items:center; gap:1rem; margin-bottom:1rem; }
.room-heading > div { display:flex; align-items:center; gap:0.75rem; }
.room-heading p { margin:0; color:#64776b; font-size:1.0625rem; }
.room-rule { width:2.5rem; height:2px; background:#8bb7a1; }
.history-toggle { display:none; }
.conversation-shell { border-color:#c9d9ce; border-radius:1rem; box-shadow:0 16px 50px -36px #183f3850; }
.room-history { padding:1rem; background:#f0f4ef; border-right:1px solid #d5dfd6; }
.history-entry { transition:background-color 160ms ease,border-color 160ms ease; }
.room-title { background:#fbfcfa; }
.room-title-label { margin:0 0 0.25rem; color:#698071; font-size:1rem; font-weight:400; }
.room-title h3 { margin:0; font-size:1.375rem; }
.room-team { padding:1.2rem 1.4rem 0; background:#fbfcfa; }
.room-team .agent-team { margin:0; padding:0 0 1rem; border:0; border-bottom:1px solid #d9e4db; border-radius:0; background:transparent; }
.room-team .agent-team legend { padding:0; margin-bottom:0.75rem; font-size:1.125rem; }
.agent-team legend > span { margin-left:0.65rem; font-size:1rem; color:#718478; font-weight:400; }
.room-team .agent-choices { gap:0.5rem; }
.room-team .agent-choices button { position:relative; display:flex; align-items:center; gap:0.5rem; padding:0.65rem 0.75rem; border-radius:0.55rem; font-size:1.0625rem; background:white; color:#526b5c; }
.seat-icon { width:1.3rem; height:1.3rem; flex-shrink:0; }
.seat-number { display:none; }
.seat-indicator { width:0.35rem; height:0.35rem; margin-left:0.2rem; border-radius:50%; background:transparent; }
.agent-choices button[aria-pressed=true] .seat-indicator { background:#26715b; }
.room-team .agent-choices button[aria-pressed=true] { background:#e3f1e8; border-color:#6f9c81; color:#183f38; box-shadow:inset 0 -2px #6f9c81; }
.room-team .agent-team > p { margin:0.65rem 0 0.25rem; }
.room-team .agent-team > button { font-size:1rem; }
.room-messages { min-height:340px; max-height:58vh; background:#fff; scrollbar-gutter:stable; }
.room-empty { min-height:290px; display:flex; flex-direction:column; justify-content:center; align-items:center; padding:1rem; text-align:center; }
.empty-monogram { display:grid; place-items:center; width:3.5rem; height:3.5rem; border:1px solid #abc6b5; border-radius:50%; font-family:SimSun,serif; color:#517460; background:#f3f8f3; font-size:1.6rem; }
.room-empty h3 { margin:1rem 0 0.75rem; font-family:'Songti SC',SimSun,serif; font-size:clamp(1.8rem,3vw,2.25rem); color:#233d2c; }
.room-empty > p { color:#687b6e; line-height:1.8; font-size:1.125rem; }
.empty-footnote { display:block; margin-top:0.75rem; font-size:1rem; color:#7b8e80; }
.message-bubble.bubble-user { border:1px solid #cee0d1; border-radius:1rem 1rem 0.2rem 1rem; background:#eaf3ec; }
.message-bubble.bubble-team { width:100%; background:#fff; padding-left:0.25rem; padding-right:0.25rem; border-radius:0; border-bottom:1px solid #e2e9e3; }
.message-speaker { display:flex; align-items:center; color:#4d6b58; font-weight:600; }
.message-prose { line-height:1.85; }
.message-actions button { padding:0.35rem 0.6rem; border:1px solid #d6e2d8; border-radius:0.4rem; background:#f8fbf8; transition:background-color 160ms ease; }
.message-actions button:hover:not(:disabled) { background:#e6f2e9; }
.message-actions button:disabled { opacity:0.45; cursor:not-allowed; }
.room-composer { background:#f8faf7; padding:1.2rem; }
.room-composer textarea { min-height:110px; background:white; border-color:#bfcfc2; line-height:1.7; box-shadow:0 4px 14px -10px #183f3840; }
.source-settings { margin-bottom:0.85rem; }
.source-settings > summary { display:flex; flex-wrap:wrap; align-items:center; gap:0.75rem; width:fit-content; color:#42634d; font-size:1.0625rem; cursor:pointer; }
.source-settings > summary::before { content:'+'; font-size:1.3rem; }
.source-settings[open] > summary::before { content:'−'; }
.source-settings > summary > span { padding:0.2rem 0.55rem; border:1px solid #d4dfd5; border-radius:0.35rem; color:#6f8274; font-size:1rem; }
.source-settings > div { margin-top:0.85rem; }
@media(max-width:1023px) { .history-toggle { display:inline-flex; } .room-history { display:none; border-right:0; border-bottom:1px solid #d5dfd6; } .room-history.is-open { display:block; } }
@media(max-width:640px) { .room-heading { align-items:start; } .room-heading > div { align-items:start; } .room-heading p { font-size:1rem; } .room-rule { margin-top:0.6rem; width:1rem; flex-shrink:0; } .room-team { padding:1rem 0.85rem 0; } .agent-team legend > span { display:block; margin:0.3rem 0 0; } .room-team .agent-choices { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); } .room-team .agent-choices button { justify-content:start; padding:0.55rem; } .room-team .agent-choices button:first-child { grid-column:1/-1; } .room-composer { padding:0.85rem; } .room-messages { padding:1rem; } .composer-hint { font-size:1rem; } }

</style>
