const delay = (ms) => new Promise((r) => setTimeout(r, ms))

const users = { demo: { password: 'demo123', display_name: '演示用户', department: '技术部' } }

const knowledge = [
    { source: '员工手册.pdf', content: 'NovaTech 员工工作时间为周一至周五 9:00-18:00，午休 12:00-13:30。公司提供五险一金、年终奖、带薪年假等福利。' },
    { source: '产品介绍.pdf', content: 'NovaTech 智能知识助手基于 RAG 架构，支持 PDF、Word、Excel 多模态文档解析，采用双路径检索保障问答准确性。' },
    { source: '安全规范.pdf', content: '公司信息安全规范要求密码至少 8 位，包含大小写字母、数字和特殊字符。重要账户需启用双因素认证。' },
    { source: '入职流程.pdf', content: '新员工入职流程：1.提交入职材料 2.签署劳动合同 3.领取办公设备 4.参加入职培训 5.熟悉团队环境。' }
]

const hotTopics = [
    '公司考勤制度是什么？', '如何申请年假？', '工资什么时候发放？',
    '入职需要哪些材料？', '如何报销差旅费？', '公司加班政策是怎样的？'
]

const documents = [
    { id: 1, original_name: '员工手册.pdf', filename: 'handbook.pdf', file_size: 2450000, upload_time: '2025-01-15 10:30', status: 'completed', is_indexed: true, chunk_count: 12 },
    { id: 2, original_name: '产品介绍.pdf', filename: 'product.pdf', file_size: 1820000, upload_time: '2025-02-01 14:20', status: 'completed', is_indexed: true, chunk_count: 8 },
    { id: 3, original_name: '安全规范.pdf', filename: 'security.pdf', file_size: 980000, upload_time: '2025-02-10 09:15', status: 'completed', is_indexed: true, chunk_count: 6 },
    { id: 4, original_name: '入职流程.pdf', filename: 'onboarding.pdf', file_size: 1250000, upload_time: '2025-03-01 11:00', status: 'completed', is_indexed: true, chunk_count: 5 }
]

const queryLogs = [
    { id: 1, question: '公司考勤制度', answer: '工作时间为周一至周五 9:00-18:00', user_id: 1, rating: 5, created_at: '2025-07-01 10:30' },
    { id: 2, question: '如何请假', answer: '通过 OA 系统提交请假申请', user_id: 1, rating: 5, created_at: '2025-07-02 14:20' },
    { id: 3, question: '报销流程', answer: '提交发票、行程单等材料', user_id: 1, rating: 4, created_at: '2025-07-03 09:15' },
    { id: 4, question: '年假规定', answer: '满一年享受 5 天带薪年假', user_id: 1, rating: 5, created_at: '2025-07-04 11:00' },
    { id: 5, question: '公司福利', answer: '五险一金、年终奖、带薪年假等', user_id: 1, rating: 5, created_at: '2025-07-05 16:40' }
]

const dashboard = {
    total_documents: 4, total_queries: 1280, total_users: 32,
    avg_rating: 4.7, recent_queries: 56, total_chunks: 31
}

const favorites = [
    { id: 1, query_log_id: 1, question: '公司考勤制度', answer: '周一至周五 9:00-18:00，午休 12:00-13:30', confidence: 95, date: '2025-07-01', time: '10:30' },
    { id: 2, query_log_id: 4, question: '年假规定', answer: '满一年 5 天，每增一年加 1 天，最多 15 天', confidence: 92, date: '2025-07-04', time: '11:00' }
]

const stopWords = new Set(['的', '了', '是', '在', '有', '和', '与', '或', '不', '也', '都', '就', '要', '会', '能', '可', '这', '那', '什么', '怎么', '如何', '哪些', '多少'])

const getKeywords = (q) => {
    const cleaned = q.toLowerCase().replace(/[？?！!，,。.\s、；;：:（）()【】\[\]"'"']/g, ' ')
    const tokens = cleaned.split(/\s+/).filter((w) => w.length >= 1 && !stopWords.has(w))
    const results = []
    for (const t of tokens) {
        if (t.length <= 2) { results.push(t); continue }
        for (let i = 0; i <= t.length - 2; i++) {
            results.push(t.substring(i, i + 2))
        }
        results.push(t)
    }
    return [...new Set(results.filter((w) => w.length >= 1))]
}

const getAnswer = (q) => {
    const keywords = getKeywords(q)
    const scored = knowledge.map((k) => {
        const c = k.content.toLowerCase()
        let score = 0
        for (const kw of keywords) {
            if (kw.length >= 2 && c.includes(kw)) score += kw.length
            else if (kw.length === 1 && c.includes(kw)) score += 0.5
        }
        return { ...k, _score: score }
    }).filter((k) => k._score > 0).sort((a, b) => b._score - a._score)

    if (!scored.length) {
        return { answer: `关于「${q}」，当前知识库暂未匹配到相关内容，您可尝试更换关键词。`, sources: [], confidence: 0 }
    }
    return {
        answer: scored[0].content,
        sources: scored.slice(0, 3).map((m, i) => ({ source: m.source, page: i + 1, similarity_score: 95 - i * 8 })),
        confidence: Math.min(98, 70 + Math.round(scored[0]._score * 5))
    }
}

const parseBody = (c) => typeof c.data === 'string' ? JSON.parse(c.data || '{}') : (c.data || {})

const mocks = {
    'POST:/api/v1/auth/login': async (c) => {
        await delay(500)
        const b = parseBody(c)
        if (users[b.username] && users[b.username].password === b.password) {
            return { code: 0, data: { token: 'mock-' + Date.now(), user_info: { id: 1, username: b.username, display_name: users[b.username].display_name, department: users[b.username].department, is_active: true } } }
        }
        throw { response: { status: 401, data: { detail: '用户名或密码错误' } } }
    },

    'POST:/api/v1/auth/register': async (c) => {
        await delay(500)
        const b = parseBody(c)
        if (!b.username || !b.password) throw { response: { status: 400, data: { detail: '用户名和密码不能为空' } } }
        if (users[b.username]) throw { response: { status: 400, data: { detail: '用户名已存在' } } }
        users[b.username] = { password: b.password, display_name: b.display_name || b.username, department: b.department || '' }
        return { code: 0, data: { token: 'mock-' + Date.now(), user_info: { id: 2, username: b.username, display_name: b.display_name || b.username, department: b.department || '', is_active: true } } }
    },

    'GET:/api/v1/auth/me': async () => {
        await delay(100)
        return { code: 0, data: { id: 1, username: 'demo', display_name: '演示用户', department: '技术部', is_active: true } }
    },

    'POST:/api/v1/query': async (c) => {
        await delay(1200)
        const b = parseBody(c)
        const r = getAnswer(b.question || '')
        return { answer: r.answer, sources: r.sources, confidence: r.confidence, query_log_id: 100 + Math.floor(Math.random() * 900) }
    },

    'POST:/api/v1/feedback': async () => { await delay(200); return { id: 1 } },
    'GET:/api/v1/feedback': async () => { await delay(100); return { list: [], total: 0 } },
    'DELETE:/api/v1/feedback': async () => { await delay(100); return {} },
    'GET:/api/v1/hot_topics': async () => { await delay(100); return { hot_topics: hotTopics } },
    'GET:/api/v1/knowledge/overview': async () => { await delay(100); return { total_documents: 4, total_chunks: 31, total_queries: 1280 } },
    'GET:/api/v1/health': async () => { await delay(50); return { status: 'healthy', version: '4.0.0' } },
    'POST:/api/v1/favorites': async () => { await delay(150); return { favorited: true, message: '已收藏' } },
    'GET:/api/v1/favorites': async () => { await delay(200); return { items: favorites, total: favorites.length } },
    'GET:/api/v1/favorites/check': async () => { await delay(80); return { favorited: false } },
    'POST:/api/v1/auth/avatar': async () => { await delay(200); return { avatar: '' } },

    'POST:/admin/login': async (c) => {
        await delay(500)
        const b = parseBody(c)
        if (b.username === 'admin' && b.password === 'admin123') {
            return { code: 0, data: { token: 'mock-admin-' + Date.now(), admin_info: { username: 'admin', role: 'super_admin' } } }
        }
        throw { response: { status: 401, data: { detail: '用户名或密码错误' } } }
    },

    'GET:/admin/dashboard': async () => { await delay(300); return { code: 0, data: dashboard } },
    'GET:/admin/documents': async () => { await delay(300); return { code: 0, data: { list: documents, total: documents.length } } },
    'GET:/admin/documents/.*/content': async () => { await delay(150); return { code: 0, data: { content: '文档内容...', chunks: [] } } },
    'POST:/admin/documents/upload': async () => { await delay(600); return { code: 0, data: { id: 5, original_name: '新文档.pdf', is_indexed: true } } },
    'DELETE:/admin/documents/': async () => { await delay(200); return { code: 0 } },
    'POST:/admin/documents/.*/reindex': async () => { await delay(500); return { code: 0, data: { chunk_count: 10 } } },
    'GET:/admin/query-logs': async () => { await delay(200); return { code: 0, data: { list: queryLogs, total: queryLogs.length } } },
    'GET:/admin/hot-questions': async () => {
        await delay(200)
        return {
            code: 0, data: [
                { question: '公司考勤制度', count: 45 }, { question: '如何请假', count: 38 },
                { question: '报销流程', count: 32 }, { question: '年假规定', count: 28 }, { question: '公司福利', count: 22 }
            ]
        }
    },
    'GET:/admin/system/config': async () => { await delay(100); return { code: 0, data: { embedding_model: 'all-MiniLM-L6-v2', llm_model: 'deepseek-chat', max_chunk_size: 800 } } },
    'GET:/admin/eval/questions': async () => { await delay(200); return { code: 0, data: { list: [], total: 0 } } },
    'POST:/admin/eval/questions': async () => { await delay(200); return { code: 0, data: { id: 1 } } },
    'PUT:/admin/eval/questions/': async () => { await delay(200); return { code: 0 } },
    'DELETE:/admin/eval/questions/': async () => { await delay(200); return { code: 0 } },
    'POST:/admin/eval/questions/.*/run': async () => { await delay(400); return { code: 0, data: { score: 85 } } },
    'POST:/admin/eval/run-batch': async () => { await delay(600); return { code: 0, data: { results: [] } } },
    'POST:/admin/eval/run-all': async () => { await delay(1000); return { code: 0, data: { total: 0 } } },
    'GET:/admin/eval/runs': async () => { await delay(100); return { code: 0, data: { list: [], total: 0 } } },
    'GET:/admin/eval/stats': async () => { await delay(100); return { code: 0, data: { total: 0, avg_score: 0 } } }
}

const findMock = (method, url) => {
    const key = `${method}:${url}`
    if (mocks[key]) return mocks[key]
    for (const pattern in mocks) {
        const [pMethod, pUrl] = pattern.split(':')
        if (pMethod !== method) continue
        const regex = new RegExp('^' + pUrl.replace(/\*\*/g, '.*').replace(/\/:[^/]+/g, '/[^/]+') + '$')
        if (regex.test(url)) return mocks[pattern]
    }
    return null
}

export const setupMockInterceptor = (axiosInstance) => {
    axiosInstance.interceptors.request.use(async (config) => {
        const fullUrl = (config.baseURL || '') + config.url
        const handler = findMock(config.method.toUpperCase(), fullUrl)
        if (handler) {
            try {
                const result = await handler(config)
                config.__mockData = result
            } catch (err) {
                config.__mockError = err
            }
            config.adapter = async () => {
                if (config.__mockError) throw config.__mockError
                return { data: config.__mockData, status: 200, statusText: 'OK', headers: {}, config, request: {} }
            }
        }
        return config
    })
}
