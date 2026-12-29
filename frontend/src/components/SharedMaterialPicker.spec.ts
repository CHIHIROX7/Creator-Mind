import { flushPromises, mount } from '@vue/test-utils'
import { expect, it, vi } from 'vitest'
import MaterialPicker from './SharedMaterialPicker.vue'
vi.mock('@/api/client', () => ({ request: vi.fn(async () => [{ id: 'shared-card', title: '构图中的视觉重心', category: '美术', content: '视觉重心与明暗对比。', source_url: 'https://example.org/art' }]) }))
it('switches material origins without losing mixed selection and resets incompatible categories', async () => {
 const view = mount(MaterialPicker, { props: { modelValue: [], personal: [{ id: 'personal-card', title: '用户笔记', filename: 'notes.txt', kind: 'fact', status: 'ready' }] as any } })
 await flushPromises()
 const buttons = view.findAll('.picker-origin button')
 await buttons[1].trigger('click')
 expect(view.findAll('.picker-results article')).toHaveLength(1)
 await view.get('.picker-results input').setValue(true)
 await view.setProps({ modelValue: ['personal-card'] })
 await view.get('select').setValue('我的素材')
 await buttons[2].trigger('click')
 expect(view.get('select').element.value).toBe('')
 expect(view.get('.picker-results').text()).toContain('视觉重心')
 await view.get('.picker-results input').setValue(true)
 expect(view.emitted('update:modelValue')?.at(-1)).toEqual([['personal-card', 'shared-card']])
 expect(view.get('.picker-selected').text()).toContain('用户笔记')
 await view.get('.picker-search input').setValue('不存在的主题')
 expect(view.text()).toContain('没有匹配素材')
 view.unmount()
})
