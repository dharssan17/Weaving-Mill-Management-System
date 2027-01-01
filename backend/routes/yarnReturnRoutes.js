const express = require('express');
const router = express.Router();
const { protect } = require('../middleware/auth');
const {
  getReturns,
  getReturn,
  createReturn,
  updateReturn,
  deleteReturn,
} = require('../controllers/yarnReturnController');

router.route('/')
  .get(protect, getReturns)
  .post(protect, createReturn);

router.route('/:id')
  .get(protect, getReturn)
  .put(protect, updateReturn)
  .delete(protect, deleteReturn);

module.exports = router;
