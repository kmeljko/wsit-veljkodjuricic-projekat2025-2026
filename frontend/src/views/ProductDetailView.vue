<template>
  <div class="container mt-4" v-if="product">
    <div class="row">
      <div class="col-md-6">
        <img :src="product.image_url || 'https://via.placeholder.com/400'" class="img-fluid rounded">
      </div>
      <div class="col-md-6">
        <h2>{{ product.name }}</h2>
        <h3 class="text-primary">{{ product.price }} RSD</h3>
        <p>{{ product.description }}</p>
        <p>Prodavac: <strong>{{ product.seller_name }}</strong></p>
        <p :class="product.quantity > 0 ? 'text-success' : 'text-danger'">Stanje: {{ product.quantity }}</p>
        
        <button @click="addToCart" class="btn btn-primary" :disabled="product.quantity === 0">U korpu</button>
      </div>
    </div>

    <div class="mt-5">
      <h4>Komentari</h4>
      <div v-for="comment in product.comments" :key="comment.id" class="card mb-2">
        <div class="card-body d-flex justify-content-between">
          <div>
            <strong>{{ comment.username }}</strong>: {{ comment.content }}
          </div>
          <button v-if="canDeleteComment" @click="deleteComment(comment.id)" class="btn btn-sm btn-danger">X</button>
        </div>
      </div>
      
      <div class="mt-3">
        <textarea v-model="newComment" class="form-control" placeholder="Ostavite komentar..."></textarea>
        <button @click="postComment" class="btn btn-secondary mt-2">Pošalji</button>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  props: ['id'],
  data() {
    return { product: null, newComment: '', currentUserRole: '', currentUserId: null };
  },
  computed: {
    canDeleteComment() {
      if (this.currentUserRole === 'admin') return true;
      if (this.product && String(this.product.seller_id) === String(this.currentUserId)) return true;
      return false;
    }
  },
  async mounted() {
    this.fetchProduct();
    this.fetchUser();
  },
  methods: {
    async fetchUser() {
      try {
        const token = localStorage.getItem('token');
        if(token) {
            const res = await axios.get('/profile', { headers: { Authorization: `Bearer ${token}` } });
            this.currentUserRole = res.data.role;
            this.currentUserId = res.data.id;
        }
      } catch (e) {}
    },
    async fetchProduct() {
      try {
        const token = localStorage.getItem('token');
        const res = await axios.get(`/products/${this.id}`, { headers: { Authorization: `Bearer ${token}` } });
        this.product = res.data;
      } catch (e) { alert("Greška"); }
    },
    async addToCart() {
      try {
        const token = localStorage.getItem('token');
        await axios.post(`/cart/add/${this.id}`, { quantity: 1 }, { headers: { Authorization: `Bearer ${token}` } });
        alert("Dodato");
      } catch (e) { alert("Greška"); }
    },
    async postComment() {
      try {
        const token = localStorage.getItem('token');
        await axios.post(`/products/${this.id}/comment`, { content: this.newComment }, { headers: { Authorization: `Bearer ${token}` } });
        this.newComment = '';
        this.fetchProduct();
      } catch (e) { alert("Greška"); }
    },
    async deleteComment(commentId) {
      try {
        const token = localStorage.getItem('token');
        await axios.delete(`/products/${this.id}/comment/delete/${commentId}`, { headers: { Authorization: `Bearer ${token}` } });
        this.fetchProduct();
      } catch (e) { alert("Greška"); }
    }
  }
};
</script>