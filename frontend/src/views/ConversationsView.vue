
<script setup lang="ts">
import { nextTick, onBeforeUnmount, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api, request, type Source } from '@/api/client'
import ResearchResults from '@/components/ResearchResults.vue'
import SourcePreview from '@/components/SourcePreview.vue'
import { conversationsApi, type Conversation, type Message, type ChatRequest } from '@/api/conversations'
import { useAuthStore } from '@/stores/auth'
import { useDraftsStore } from '@/stores/drafts'

const router = useRouter()
const route = useRoute()
const mode = ref<ChatRequest['mode']>('auto')
const sourceScope = ref('none')
const pickedSources = ref<string[]>([])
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
  return /API_KEY|后端|模型密钥|余额不足|模型配置/.test(text) ? '助手暂时不可用，请稍后重试或联系维护人员。' : text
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
  const id = activeId.value
  const version = selectionVersion
  const body: ChatRequest = retry || {
    request_id: crypto.randomUUID(), content: text, mode: mode.value,
    use_sources: sourceScope.value !== 'none',
    source_ids: sourceScope.value === 'picked' ? pickedSources.value :
      sourceScope.value && sourceScope.value !== 'none' ? [sourceScope.value] : null,
    search_mode: searchMode.value,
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
  <div class="space-y-5">
    <div>
      <p class="text-[11px] font-semibold uppercase tracking-[0.18em] text-brand-600">
        Conversation workspace
      </p>
      <h2 class="mt-1 text-2xl font-semibold text-ink-950">
        创作助手
      </h2>
      <p class="mt-2 text-sm text-ink-500">
        聊想法、找资料、写文章、查事实，在一个对话中逐步完成创作。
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

    <div class="panel grid min-h-[620px] overflow-hidden md:grid-cols-[270px_minmax(0,1fr)]">
      <aside class="border-b border-ink-200 bg-ink-50/70 p-4 md:border-b-0 md:border-r">
        <button
          type="button"
          class="btn-primary w-full"
          :disabled="busy || actionBusy"
          @click="addConversation"
        >
          ＋ 新建对话
        </button>

        <div class="mt-5 text-xs font-semibold text-ink-500">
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
            class="flex items-center gap-1 rounded-xl border px-2 py-2"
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
              <span class="block text-[11px] text-ink-400">
                {{ new Date(item.updated_at).toLocaleString('zh-CN') }}
              </span>
            </button>

            <button
              type="button"
              class="rounded px-1 text-xs text-ink-500 hover:bg-white"
              :aria-label="`重命名${item.title}`"
              title="重命名"
              :disabled="actionBusy"
              @click="openRename(item)"
            >
              改
            </button>

            <button
              type="button"
              class="rounded px-1 text-xs text-red-500 hover:bg-red-50"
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

      <section class="flex min-h-[620px] min-w-0 flex-col">
        <template v-if="activeId">
          <div class="border-b border-ink-100 px-5 py-4 text-sm font-semibold text-ink-900">
            <div class="flex flex-wrap items-center justify-between gap-3">
              <span>{{ conversations.find((item) => item.id === activeId)?.title || '对话' }}</span>
              <button type="button" class="text-sm font-medium text-brand-700 hover:underline" @click="memoryOpen = !memoryOpen; memoryOpen && !memory && loadMemory()">{{ memoryOpen ? '收起记忆' : '管理记忆' }}</button>
            </div>
          </div>
          <section v-if="memoryOpen" class="border-b border-ink-100 bg-brand-50/50 px-5 py-4" aria-label="对话记忆">
            <div class="flex flex-wrap items-center justify-between gap-2">
              <h3 class="font-semibold text-ink-900">助手会参考的长期记忆</h3>
              <button v-if="memory?.long_term_memories.length" type="button" class="text-sm text-rose-700 hover:underline" @click="clearMemories">清空全部</button>
              <button v-if="memory?.summary" type="button" class="text-sm text-ink-600 hover:underline" @click="clearSummary">清除本会话摘要</button>
            </div>
            <p v-if="memoryLoading" role="status" class="mt-2 text-sm text-ink-500">正在读取记忆…</p>
            <p v-else-if="memoryError" role="alert" class="mt-2 text-sm text-rose-700">{{ memoryError }}</p>
            <template v-else-if="memory">
              <p v-if="memory.summary" class="mt-3 text-sm leading-6 text-ink-600">{{ memory.summary.summary }}</p>
              <ul v-if="memory.long_term_memories.length" class="mt-3 space-y-2">
                <li v-for="item in memory.long_term_memories" :key="item.id" class="flex items-start justify-between gap-3 rounded-xl border border-brand-100 bg-white px-3 py-2 text-sm">
                  <span><span class="mr-2 text-xs text-brand-700">{{ item.memory_type === 'preference' ? '偏好' : item.memory_type === 'constraint' ? '约束' : '事实' }}</span>{{ item.content }}</span>
                  <button type="button" class="shrink-0 text-xs text-rose-700 hover:underline" @click="deleteMemory(item.id)">删除</button>
                </li>
              </ul>
              <p v-else class="mt-2 text-sm text-ink-500">目前没有长期记忆。用户明确表达的偏好或要求可能会被保存。</p>
            </template>
          </section>

          <div
            ref="messageArea"
            class="flex-1 space-y-4 overflow-y-auto px-5 py-6"
            style="max-height: 65vh; min-height: 330px"
          >
            <p
              v-if="!messages.length"
              class="pt-20 text-center text-sm text-ink-400"
            >
              从一个想法开始，让助手帮你把它变成内容。
            </p>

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
                class="min-w-0 max-w-[96%] rounded-2xl px-4 py-3 sm:max-w-[90%]"
                :class="
                  message.role === 'user'
                    ? 'bg-brand-100 text-ink-900'
                    : 'bg-ink-100 text-ink-800'
                "
              >
                <p class="mb-1 text-[11px] opacity-60">
                  {{
                    message.role === 'user'
                      ? '我'
                      : message.role === 'assistant'
                        ? '助手'
                        : '系统'
                  }}
                </p>

                <p class="whitespace-pre-wrap break-words text-sm leading-6">
                  {{ message.content }}
                </p>

                <template v-if="message.role === 'assistant'">
                  <div class="mt-3 flex flex-wrap gap-3 text-xs text-brand-700">
                    <button type="button" @click="copyMessage(message)">复制回复</button>
                    <button v-if="message.workflow_result?.draft" type="button" @click="editArticle(message)">带到文章编辑器</button>
                    <button v-if="message.workflow_result?.intent === 'retrieve_material' && evidenceFor(message).length" type="button" @click="useForWriting(message)">用这些资料写作</button>
                  </div>
                  <details v-if="evidenceFor(message).length || message.workflow_result?.result?.verification" class="mt-4">
                    <summary class="cursor-pointer text-sm text-brand-700">查看资料与核查结果</summary>
                    <ResearchResults class="mt-3" :sources="evidenceFor(message)" :verification="message.workflow_result?.result?.verification" />
                    <div class="mt-3 flex flex-wrap gap-2">
                      <button v-for="source in evidenceFor(message).filter((item, i, all) => all.findIndex((other) => other.source_id === item.source_id) === i)" :key="source.source_id" type="button" class="rounded border bg-white px-2 py-1 text-xs" @click="previewSource(source.source_id)">预览全文 · {{ source.title }}</button>
                    </div>
                  </details>
                </template>
                <div v-if="message.role === 'user' && message.workflow_result?.status === 'failed'" class="mt-2 text-xs text-red-700">
                  <p>{{ errorMessage(new Error(message.workflow_result.error_message || '这次回复未完成')) }}</p>
                  <button v-if="message.workflow_result.request" type="button" class="mt-1 underline" :disabled="busy" @click="sendMessage(message.workflow_result!.request)">重试这条消息</button>
                </div>
                <p class="mt-1 text-right text-[10px] opacity-50">
                  {{ new Date(message.created_at).toLocaleString('zh-CN') }}
                </p>
              </div>
            </div>
            <p v-if="busy" role="status" class="animate-pulse text-sm text-brand-700">助手正在思考并处理请求…</p>
          </div>

          <form
            class="border-t border-ink-100 p-4"
            @submit.prevent="sendMessage()"
          >
            <div v-if="!messages.length" class="mb-4 flex flex-wrap gap-2">
              <button type="button" class="rounded-full border px-3 py-2 text-xs" @click="startPrompt('chat', '帮我构思三个有趣的文章选题')">找点灵感</button>
              <button type="button" class="rounded-full border px-3 py-2 text-xs" @click="startPrompt('retrieve_material', '查找关于')">查找资料</button>
              <button type="button" class="rounded-full border px-3 py-2 text-xs" @click="startPrompt('create_content', '请写一篇关于')">写一篇文章</button>
              <button type="button" class="rounded-full border px-3 py-2 text-xs" @click="startPrompt('fact_check', '请核查：')">核查表述</button>
            </div>
            <div class="mb-3 grid gap-2 sm:grid-cols-2">
              <label class="text-xs text-ink-500">处理方式
                <select v-model="mode" aria-label="处理方式" class="mt-1 w-full rounded-lg border bg-white p-2 text-sm" :disabled="busy">
                  <option value="auto">自动识别</option><option value="chat">聊想法</option><option value="retrieve_material">查找资料</option><option value="create_content">生成文章</option><option value="fact_check">事实核查</option>
                </select>
              </label>
              <label class="text-xs text-ink-500">参考资料
                <select v-model="sourceScope" aria-label="参考资料" class="mt-1 w-full rounded-lg border bg-white p-2 text-sm" :disabled="busy">
                  <option value="none">不使用素材</option><option value="">全部事实素材</option>
                  <option v-if="pickedSources.length" value="picked">刚才检索到的素材（{{ pickedSources.length }} 份）</option>
                  <option v-for="source in sources" :key="source.id" :value="source.id">{{ source.title }}</option>
                </select>
              </label>
            </div>
            <label v-if="sourceScope !== 'none'" class="mb-3 flex items-center gap-2 text-xs text-ink-500">检索方式
              <select v-model="searchMode" aria-label="检索方式" class="rounded border bg-white p-1"><option value="keyword">关键词检索</option><option value="semantic">语义检索</option></select>
            </label>
            <label for="conversation-draft" class="sr-only">
              输入消息
            </label>

            <textarea
              id="conversation-draft"
              v-model="draft"
              rows="3"
              maxlength="12000"
              placeholder="输入消息，Enter 发送，Shift+Enter 换行"
              class="w-full resize-y rounded-xl border border-ink-200 p-3 text-sm text-ink-900"
              @keydown="handleKeydown"
            ></textarea>

            <div class="mt-2 flex items-center justify-between gap-3">
              <span class="text-xs text-ink-400">
                Enter 发送 · Shift+Enter 换行 · AI 内容请核对
              </span>

              <button
                type="submit"
                class="btn-primary"
                :disabled="busy || actionBusy || !draft.trim()"
              >
                {{ busy ? '回复中…' : '发送' }}
              </button>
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
