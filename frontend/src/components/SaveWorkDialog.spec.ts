import { flushPromises, mount } from '@vue/test-utils'
import { afterEach, expect, it, vi } from 'vitest'
import { worksApi } from '@/api/works'
import SaveWorkDialog from './SaveWorkDialog.vue'

afterEach(() => vi.restoreAllMocks())
it('creates a project once and retains it if work saving needs a retry', async () => {
  vi.spyOn(worksApi, 'projects').mockResolvedValue([])
  const project = vi.spyOn(worksApi, 'createProject').mockResolvedValue({ id: 'p', title: '专题', created_at: '' })
  const create = vi.spyOn(worksApi, 'create').mockRejectedValueOnce(new Error('保存失败')).mockResolvedValueOnce({ id: 'w', title: '文章', content: '正文', project_id: 'p', created_at: '', updated_at: '' })
  const view = mount(SaveWorkDialog, { props: { payload: { title: '文章', content: '正文' } } })
  await flushPromises()
  await view.get('select').setValue('new')
  await view.findAll('input')[1].setValue('专题')
  await view.get('form').trigger('submit')
  await flushPromises()
  expect(view.text()).toContain('保存失败')
  expect(view.emitted('saved')).toBeUndefined()
  await view.get('form').trigger('submit')
  await flushPromises()
  expect(project).toHaveBeenCalledTimes(1)
  expect(create).toHaveBeenLastCalledWith('文章', '正文', { project_id: 'p' })
  expect(view.emitted('saved')).toHaveLength(1)
  view.unmount()
})
