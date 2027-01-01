// The Windows installer sends credentials through stdin so they stay out of command history.
const fs = require('fs');
const mongoose = require('mongoose');
const User = require('../models/User');

async function createAdmin() {
  const { email, password } = JSON.parse(fs.readFileSync(0, 'utf8'));
  await mongoose.connect(process.env.MONGODB_URI, { serverSelectionTimeoutMS: 5000 });
  await User.init();
  if (!await User.exists({ role: 'admin' })) {
    await User.create({ email, password, username: 'admin', role: 'admin' });
  }
}

createAdmin().catch(error => {
  console.error('Could not create the administrator.', error.message);
  process.exitCode = 1;
}).finally(() => mongoose.disconnect());
