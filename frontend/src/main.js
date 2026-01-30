import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import axios from 'axios' 

import 'bootstrap/dist/css/bootstrap.min.css';
import 'bootstrap';

axios.defaults.baseURL = 'http://127.0.0.1:5000';
const app = createApp(App)

app.use(router)
app.mount('#app')