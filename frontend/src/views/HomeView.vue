<template>
    <div class="container mt-4">
        <div class="d-flex justify-content-between align-items-center mb-4">
            <h1>Prodavnica</h1>
            <router-link v-if="['prodavac', 'admin'].includes(currentUserRole)" to="/add-product"
                class="btn btn-success">
                + Dodaj novi proizvod
            </router-link>
        </div>

        <div class="row">
            <div class="col-md-4 mb-4" v-for="product in products" :key="product.id">
                <div class="card h-100 shadow-sm">
                    <img :src="product.image_url && product.image_url.startsWith('http') ? product.image_url : 'https://via.placeholder.com/300x200?text=Nema+slike'"
                        class="card-img-top" style="height: 200px; object-fit: cover;">
                    <div class="card-body">
                        <h5 class="card-title">
                            <router-link :to="{name: 'product-detail', params: {id: product.id}}">
                                {{ product.name }}
                            </router-link>
                        </h5>
                        <p class="card-text text-muted small">{{ product.description }}</p>
                        <div class="d-flex justify-content-between align-items-center mb-2">
                            <span class="h5 text-primary mb-0">{{ product.price }} RSD</span>
                            <span class="badge" :class="product.quantity > 0 ? 'bg-success' : 'bg-danger'">
                                {{ product.quantity > 0 ? 'Na stanju: ' + product.quantity : 'Nema na stanju' }}
                            </span>
                        </div>
                        <p class="small text-secondary mb-0">Prodavac: {{ product.seller_name }}</p>
                    </div>
                    <div class="card-footer bg-white border-top-0 d-flex justify-content-between">
                        <button class="btn btn-outline-primary btn-sm" @click="addToCart(product)"
                            :disabled="product.quantity === 0">
                            U korpu
                        </button>
                        <div v-if="canDelete(product)">
                            <router-link :to="{name: 'edit-product', params: {id: product.id}}"
                                class="btn btn-outline-secondary btn-sm mx-1">Izmeni</router-link>
                            <button class="btn btn-outline-danger btn-sm"
                                @click="deleteProduct(product.id)">Obriši</button>
                        </div>
                    </div>
                </div>
            </div>
        </div>
        <div v-if="products.length === 0" class="alert alert-info text-center">Nema proizvoda.</div>
    </div>
</template>

<script>
    import axios from 'axios';

    export default {
        data() {
            return {
                products: [],
                currentUserRole: '',
                currentUserId: null
            };
        },
        async mounted() {
            await this.fetchUser();
            await this.fetchProducts();
        },
        methods: {
            async fetchUser() {
                try {
                    const token = localStorage.getItem('token');
                    if (token) {
                        const res = await axios.get('/profile', { headers: { Authorization: `Bearer ${token}` } });
                        this.currentUserRole = res.data.role;
                        this.currentUserId = res.data.id;
                    }
                } catch (e) { }
            },
            async fetchProducts() {
                try {
                    const token = localStorage.getItem('token');
                    const config = token ? { headers: { Authorization: `Bearer ${token}` } } : {};
                    const response = await axios.get('/products', config);
                    this.products = response.data;
                } catch (err) { }
            },
            canDelete(product) {
                if (this.currentUserRole === 'admin') return true;
                if (this.currentUserRole === 'prodavac' && String(product.seller_id) === String(this.currentUserId)) return true;
                return false;
            },
            async deleteProduct(id) {
                if (!confirm("Da li ste sigurni?")) return;
                try {
                    const token = localStorage.getItem('token');
                    await axios.delete(`/products/delete/${id}`, {
                        headers: { Authorization: `Bearer ${token}` }
                    });
                    this.fetchProducts();
                } catch (err) {
                    alert("Greška: " + (err.response?.data?.msg || "Greška"));
                }
            },
            async addToCart(product) {
                try {
                    const token = localStorage.getItem('token');
                    if (!token) {
                        this.$router.push('/login');
                        return;
                    }
                    await axios.post(`/cart/add/${product.id}`, { quantity: 1 }, {
                        headers: { Authorization: `Bearer ${token}` }
                    });
                    alert("Dodato u korpu!");
                } catch (err) {
                    alert("Greška: " + (err.response?.data?.msg || "Greška"));
                }
            }
        }
    };
</script>