const express = require('express');
const router = express.Router();
const { protect } = require('../middleware/auth');
const {
  getSuppliers,
  getSuppliersDropdown,
  getSupplier,
  createSupplier,
  updateSupplier,
  deleteSupplier,
} = require('../controllers/yarnSupplierController');

router.route('/')
  .get(protect, getSuppliers)
  .post(protect, createSupplier);

router.get('/dropdown', protect, getSuppliersDropdown);

router.route('/:id')
  .get(protect, getSupplier)
  .put(protect, updateSupplier)
  .delete(protect, deleteSupplier);

module.exports = router;
