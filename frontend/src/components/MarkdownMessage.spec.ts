import { mount } from '@vue/test-utils'
import { expect, it } from 'vitest'
import MarkdownMessage from './MarkdownMessage.vue'
it('renders emphasis, headings, lists, quotes, code and tables', () => {
 const view = mount(MarkdownMessage, { props: { content: '## 选题\n\n**角度**与*说明*\n\n- 第一项\n- 第二项\n\n> 引用\n\n```js\nconst a = 1\n```\n\n| 名称 | 说明 |\n| --- | --- |\n| 甲 | 乙 |' } })
 expect(view.get('h2').text()).toBe('选题');expect(view.get('strong').text()).toBe('角度');expect(view.get('em').text()).toBe('说明')
 expect(view.findAll('li')).toHaveLength(2);expect(view.get('blockquote').text()).toBe('引用');expect(view.get('pre code').text()).toContain('const a = 1');expect(view.get('table').text()).toContain('甲')
})
it('escapes raw HTML, rejects script links and does not load external images', () => {
 const view = mount(MarkdownMessage, { props: { content: '<script>alert(1)</script>\n<img src=x onerror=alert(1)>\n[危险](javascript:alert(1))\n![远程图片](https://example.org/image.png)\n[安全链接](https://example.org/page)' } })
 expect(view.find('script').exists()).toBe(false);expect(view.find('img').exists()).toBe(false)
 expect(view.findAll('a')).toHaveLength(1);expect(view.get('a').attributes('href')).toBe('https://example.org/page');expect(view.get('a').attributes('rel')).toBe('noopener noreferrer')
})
