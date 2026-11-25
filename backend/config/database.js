const mongoose = require('mongoose');

const connectDB = async () => {
  const mongoURI = process.env.MONGODB_URI || 'mongodb://localhost:27017/weaving_mill_db';
  console.log('[MONGODB] Attempting to connect to MongoDB...');
  console.log('[MONGODB] URI:', mongoURI.replace(/\/\/.*@/, '//***:***@')); // Hide credentials in logs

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
    console.error('\n[MONGODB] 💡 Troubleshooting:');
    console.error('   1. Check your MONGODB_URI in the .env file');
    console.error('   2. For MongoDB Atlas:');
    console.error('      - Ensure your current IP is whitelisted (Atlas → Network Access → Add Current IP Address / 0.0.0.0/0)');
    console.error('      - Verify username and password');
    console.error('   3. For Local MongoDB: Ensure mongod service is running');
  }
};

module.exports = connectDB;
