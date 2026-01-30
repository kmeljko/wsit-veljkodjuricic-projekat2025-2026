import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'
import LoginView from '../views/LoginView.vue'
import RegisterView from '../views/RegisterView.vue'
import ProfileView from '../views/ProfileView.vue'
import AddProductView from '../views/AddProductView.vue'
import CartView from '../views/CartView.vue'
import ProductDetailView from '../views/ProductDetailView.vue'
import AdminView from '../views/AdminView.vue'
import EditProductView from '../views/EditProductView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', name: 'home', component: HomeView },
    { path: '/login', name: 'login', component: LoginView },
    { path: '/register', name: 'register', component: RegisterView },
    { path: '/profile', name: 'profile', component: ProfileView },
    { path: '/add-product', name: 'add-product', component: AddProductView },
    { path: '/cart', name: 'cart', component: CartView },
    { path: '/product/:id', name: 'product-detail', component: ProductDetailView, props: true },
    { path: '/admin', name: 'admin', component: AdminView },
    { path: '/edit-product/:id', name: 'edit-product', component: EditProductView, props: true },
  ]
})

export default router