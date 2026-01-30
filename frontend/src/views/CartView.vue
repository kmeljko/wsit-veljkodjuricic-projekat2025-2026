<template>
  <div class="container mt-5">
    <h2>Korpa</h2>
    <div v-if="cartItems.length > 0">
      <table class="table align-middle">
        <thead><tr><th>Proizvod</th><th>Cena</th><th>Količina</th><th>Ukupno</th><th>Opcije</th></tr></thead>
        <tbody>
          <tr v-for="item in cartItems" :key="item.product_id">
            <td>{{ item.name }}</td>
            <td>{{ item.price }} RSD</td>
            <td style="width: 150px;">
              <div class="input-group input-group-sm">
                <button @click="updateQuantity(item.product_id, item.quantity - 1)" class="btn btn-outline-secondary">-</button>
                <input type="text" class="form-control text-center" :value="item.quantity" readonly>
                <button @click="updateQuantity(item.product_id, item.quantity + 1)" class="btn btn-outline-secondary">+</button>
              </div>
            </td>
            <td>{{ item.total_price }} RSD</td>
            <td><button @click="removeItem(item.product_id)" class="btn btn-danger btn-sm">Izbaci</button></td>
          </tr>
        </tbody>
      </table>
      <div class="d-flex justify-content-end">
        <h4>Ukupno: {{ total }} RSD</h4>
      </div>
      <button @click="checkout" class="btn btn-primary w-100 mt-3">Kupi</button>
    </div>
    <div v-else class="alert alert-info">Korpa je prazna.</div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  data() { return { cartItems: [] }; },
  computed: {
    total() { return this.cartItems.reduce((s, i) => s + parseFloat(i.total_price), 0); }
  },
  mounted() { this.fetchCart(); },
  methods: {
    async fetchCart() {
      try {
        const token = localStorage.getItem('token');
        const res = await axios.get('/cart', { headers: { Authorization: `Bearer ${token}` } });
        this.cartItems = res.data;
      } catch (e) {}
    },
    async updateQuantity(id, newQty) {
      if (newQty < 1) return;
      try {
        const token = localStorage.getItem('token');
        await axios.put(`/cart/update/${id}`, { quantity: newQty }, { headers: { Authorization: `Bearer ${token}` } });
        this.fetchCart();
      } catch (e) { alert(e.response?.data?.msg || "Greška"); }
    },
    async removeItem(id) {
        try {
            const token = localStorage.getItem('token');
            await axios.delete(`/cart/delete/${id}`, { headers: { Authorization: `Bearer ${token}` } });
            this.fetchCart();
        } catch (e) {}
    },
    async checkout() {
      try {
        const token = localStorage.getItem('token');
        await axios.post('/checkout', {}, { headers: { Authorization: `Bearer ${token}` } });
        alert("Uspešna kupovina!");
        this.cartItems = [];
      } catch (e) { alert(e.response?.data?.msg || "Greška"); }
    }
  }
};
</script>