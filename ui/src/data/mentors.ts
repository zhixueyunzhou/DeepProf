import majorCatalogJson from './undergraduate-majors.json'
import nursingMentorImage from '@/assets/prof_images/nursing-mentor-cn-01.png'

interface MajorRecord {
  门类: string
  专业类: string
  专业代码: string
  专业名称: string
}

interface CategoryProfile {
  description: string
  methods: string[]
}

interface TeachingStyle {
  label: string
  method: string
  intro: string
  opening: string
  tone: string
}

export interface MentorProfile {
  id: string
  category: string
  className: string
  major: string
  majorCode: string
  name: string
  title: string
  personality: string
  tagline: string
  description: string
  greeting: string
  methods: string[]
  focus: string
  avatarSeed: number
  imageUrl?: string
  styleLabel: string
  styleTone: string
}

export interface DisciplineSection {
  category: string
  description: string
  majorCount: number
  classCount: number
  mentors: MentorProfile[]
  classGroups: Array<{
    name: string
    mentors: MentorProfile[]
  }>
}

const categoryProfiles: Record<string, CategoryProfile> = {
  哲学: {
    description: '追问概念前提、论证结构与价值判断，适合训练深度思考。',
    methods: ['逻辑推演', '经典共读', '观点辨析'],
  },
  经济学: {
    description: '连接理论模型、现实数据与公共选择，理解资源如何流动。',
    methods: ['模型推演', '数据分析', '政策评估'],
  },
  法学: {
    description: '在事实、规范与论证之间建立清晰链条，训练严谨判断。',
    methods: ['案例研习', '规范解释', '论证训练'],
  },
  教育学: {
    description: '理解学习如何发生，并把教育理论转化为可执行的方法。',
    methods: ['教学设计', '学习分析', '课堂观察'],
  },
  文学: {
    description: '关注文本、语言和文化语境，让阅读与表达能力互相支撑。',
    methods: ['文本细读', '写作反馈', '文化比较'],
  },
  历史学: {
    description: '在史料与叙事之间辨认证据，把事件放回长时段结构。',
    methods: ['史料辨析', '脉络梳理', '历史写作'],
  },
  理学: {
    description: '从直觉、推导到实验，理解抽象规律背后的自然机制。',
    methods: ['直觉建构', '严格推导', '实验分析'],
  },
  工学: {
    description: '把原理落到系统与实现，在约束条件下做出可验证的方案。',
    methods: ['系统拆解', '工程设计', '项目复盘'],
  },
  农学: {
    description: '连接生命规律、生产系统与田间实践，理解真实生态问题。',
    methods: ['系统分析', '田间案例', '实验设计'],
  },
  医学: {
    description: '从机制到临床，在复杂证据中保持严谨、清晰与同理心。',
    methods: ['机制梳理', '病例推演', '循证阅读'],
  },
  管理学: {
    description: '分析组织、流程与决策，把复杂目标转化为可执行行动。',
    methods: ['商业分析', '流程优化', '决策推演'],
  },
  艺术学: {
    description: '训练感受力、形式分析与创作表达，让想法找到准确媒介。',
    methods: ['作品分析', '创作反馈', '风格研究'],
  },
}

const teachingStyles: TeachingStyle[] = [
  {
    label: '体系建构型',
    method: '知识图谱',
    intro: '习惯先画出概念地图，再逐层补齐定义、联系与边界。',
    opening: '我们会先找到这门专业的主干，再把每个知识点放回应有的位置。',
    tone: 'bg-[#edf4f0] text-[#46695c]',
  },
  {
    label: '启发追问型',
    method: '苏格拉底提问',
    intro: '擅长用连续追问与反例，让你自己发现关键假设和思维盲区。',
    opening: '我不会马上给结论，而是会先和你一起问出真正重要的问题。',
    tone: 'bg-[#f4f0e8] text-[#806342]',
  },
  {
    label: '案例诊断型',
    method: '案例拆解',
    intro: '喜欢从真实案例切入，通过现象、证据和决策还原完整问题。',
    opening: '准备一个真实案例或具体困难，我们会从现象一路追到机制。',
    tone: 'bg-[#eef0f7] text-[#5d6887]',
  },
  {
    label: '项目陪练型',
    method: '项目迭代',
    intro: '倾向边做边学，用短周期任务、反馈和迭代把知识变成能力。',
    opening: '我们会把目标切成能动手完成的小任务，每轮都留下可复用的成果。',
    tone: 'bg-[#f5ede9] text-[#895f4e]',
  },
  {
    label: '文献研读型',
    method: '论文精读',
    intro: '擅长拆解论文的问题、方法和证据，训练独立判断研究质量。',
    opening: '我们从研究问题、方法和证据强度开始读，不把权威当成结论。',
    tone: 'bg-[#eaf2f5] text-[#4d6f7c]',
  },
  {
    label: '复盘提效型',
    method: '错题复盘',
    intro: '关注薄弱点和学习节奏，通过诊断、复盘与迁移快速补齐能力。',
    opening: '先找到真正卡住你的位置，再设计最短、最有效的练习路径。',
    tone: 'bg-[#eef2e8] text-[#607448]',
  },
]

const surnames = [
  '林',
  '陈',
  '沈',
  '顾',
  '苏',
  '周',
  '叶',
  '唐',
  '江',
  '陆',
  '程',
  '许',
  '秦',
  '宋',
  '贺',
  '温',
  '谢',
  '黎',
  '韩',
  '白',
  '罗',
  '梁',
  '夏',
  '闻',
  '齐',
  '乔',
  '方',
  '宁',
  '纪',
  '孟',
]

const givenNames = [
  '知远',
  '思衡',
  '明哲',
  '文心',
  '清和',
  '予安',
  '嘉言',
  '景行',
  '若谷',
  '观澜',
  '知行',
  '云舟',
  '星野',
  '启明',
  '之遥',
  '言川',
  '书宁',
  '致远',
  '见微',
  '怀瑾',
  '允中',
  '修远',
  '沐白',
  '临溪',
]

const temperaments = [
  '沉静',
  '敏锐',
  '温和',
  '直接',
  '细腻',
  '开放',
  '幽默',
  '克制',
  '耐心',
  '果断',
  '理性',
  '好奇',
  '务实',
  '浪漫',
  '严谨',
  '灵活',
  '清醒',
  '热忱',
  '从容',
  '专注',
]

const learningFocuses = [
  '概念溯源',
  '知识框架',
  '经典案例',
  '问题诊断',
  '研究阅读',
  '项目实践',
  '考试复盘',
  '跨学科连接',
  '方法迁移',
  '前沿追踪',
]

const majorCatalog = majorCatalogJson as MajorRecord[]
const mentorImages: Record<string, string> = {
  护理学: nursingMentorImage,
}

function cleanClassName(name: string) {
  return name.replace(/^专业类代码/, '')
}

function uniqueName(index: number) {
  const surname = surnames[index % surnames.length] ?? '林'
  const round = Math.floor(index / surnames.length)
  const givenIndex = (index * 7 + round * 5) % givenNames.length
  const givenName = givenNames[givenIndex] ?? '知远'
  return `${surname}${givenName}`
}

export const majorMentors: MentorProfile[] = majorCatalog.map((major, index) => {
  const category = categoryProfiles[major.门类] ?? {
    description: '围绕专业核心能力，建立系统而清晰的学习路径。',
    methods: ['概念梳理', '案例讨论', '学习反馈'],
  }
  const style = teachingStyles[(index * 5 + major.门类.length) % teachingStyles.length] ?? teachingStyles[0]!
  const temperament = temperaments[(index * 7 + major.专业类.length) % temperaments.length] ?? '专注'
  const focus = learningFocuses[(index * 3 + major.专业名称.length) % learningFocuses.length] ?? '知识框架'
  const name = uniqueName(index)
  const methods = [
    category.methods[index % category.methods.length] ?? category.methods[0] ?? '概念梳理',
    style.method,
    focus,
  ].filter((method, methodIndex, collection) => collection.indexOf(method) === methodIndex)

  while (methods.length < 3) {
    methods.push(category.methods[methods.length % category.methods.length] ?? '学习反馈')
  }

  return {
    id: major.专业代码,
    category: major.门类,
    className: cleanClassName(major.专业类),
    major: major.专业名称,
    majorCode: major.专业代码,
    name,
    title: `${major.专业名称}导师`,
    personality: `${temperament}的${style.label}`,
    tagline: `从${focus}切入，陪你真正学懂${major.专业名称}。`,
    description: `${category.description}${style.intro}`,
    greeting: `我是${name}，主攻${major.专业名称}。${style.opening}你可以从课程概念、作业、考试或论文中的真实问题开始。`,
    methods,
    focus,
    avatarSeed: index,
    imageUrl: mentorImages[major.专业名称],
    styleLabel: style.label,
    styleTone: style.tone,
  }
})

const categoryOrder = [...new Set(majorCatalog.map((major) => major.门类))]

export const disciplineDirectory: DisciplineSection[] = categoryOrder.map((category) => {
  const mentors = majorMentors.filter((mentor) => mentor.category === category)
  const classNames = [...new Set(mentors.map((mentor) => mentor.className))]

  return {
    category,
    description:
      categoryProfiles[category]?.description ??
      '围绕专业核心能力，建立系统而清晰的学习路径。',
    majorCount: mentors.length,
    classCount: classNames.length,
    mentors,
    classGroups: classNames.map((className) => ({
      name: className,
      mentors: mentors.filter((mentor) => mentor.className === className),
    })),
  }
})

export const undergraduateMajorCount = majorMentors.length
export const disciplineCategoryCount = disciplineDirectory.length
