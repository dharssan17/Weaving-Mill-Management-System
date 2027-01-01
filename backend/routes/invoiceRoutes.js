const express = require('express');
const router = express.Router();
const {
  getInvoices,
  getInvoice,
  createInvoice,
  updateInvoice,
  deleteInvoice,
} = require('../controllers/invoiceController');
const { protect } = require('../middleware/auth');

// All routes are protected
router.use(protect);

// CRUD routes
router
  .route('/')
  .get(getInvoices)
  .post(createInvoice); // Only admin can create invoices

router
  .route('/:id')
  .get(getInvoice)
  .put(updateInvoice) // Only admin can update invoices
  .delete(deleteInvoice); // Only admin can delete invoices

module.exports = router;



