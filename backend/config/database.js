const mongoose = require('mongoose');

const connectDB = async () => {
  const mongoURI = process.env.MONGODB_URI || 'mongodb://127.0.0.1:27017/weaving_mill_db';
  console.log('[MONGODB] Attempting to connect to MongoDB...');

  mongoose.connection.on('connected', () => {
    console.log('[MONGODB] ✅ Connected successfully to MongoDB');
  });

  mongoose.connection.on('error', (err) => {
    console.error(`[MONGODB] ❌ Runtime Error: ${err.message}`);
  });

  mongoose.connection.on('disconnected', () => {
    console.warn('[MONGODB] ⚠️  Disconnected from MongoDB. Attempting to reconnect...');
  });

  try {
    const conn = await mongoose.connect(mongoURI, {
      serverSelectionTimeoutMS: 10000, // 10 seconds timeout
    });

    console.log(`[MONGODB] ✅ Initial connection established`);
    console.log(`[MONGODB] Host: ${conn.connection.host}`);
    console.log(`[MONGODB] Database: ${conn.connection.name}`);
    console.log(`[MONGODB] Ready State: ${conn.connection.readyState} (1=connected)`);
  } catch (error) {
    console.error(`[MONGODB] ❌ Initial Connection Error: ${error.message}`);
    console.error(`[MONGODB] Error Code: ${error.code || 'N/A'}`);
    console.error('Check MONGODB_URI and the MongoDB service.');
    throw error;
  }
};

module.exports = connectDB;
