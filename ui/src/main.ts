import 'katex/dist/katex.min.css'
import 'highlight.js/styles/github-dark.css'
import './assets/style.css'
import './assets/markdown.css'

import { createApp } from 'vue'
import App from './App.vue'
import router from './router'

const app = createApp(App)

app.use(router)

app.mount('#app')
