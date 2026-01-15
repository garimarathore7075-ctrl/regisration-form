# Firebase Setup Guide for Registration Form

## Overview
This registration form stores user data in **Firebase Firestore**. Follow these steps to configure Firebase for your Android app.

---

## Step 1: Create a Firebase Project

1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Click **"Add project"** or select an existing project
3. Enter your project name (e.g., "Registration Form App")
4. Accept terms and click **"Continue"**
5. Enable Google Analytics (optional)
6. Click **"Create project"**

---

## Step 2: Register Your App

1. In the Firebase Console, click on the **"Project Overview"** page
2. Click the **Web icon** (`</>`) to add a web app
3. Enter an app nickname (e.g., "Registration Form")
4. **Do NOT** check "Set up Firebase Hosting"
5. Click **"Register app"**

---

## Step 3: Get Firebase Configuration

After registering your app, Firebase will display your configuration. It looks like this:

```javascript
const firebaseConfig = {
  apiKey: "AIzaSyXXXXXXXXXXXXXXXXXXXXXXXXXXXX",
  authDomain: "your-project.firebaseapp.com",
  projectId: "your-project-id",
  storageBucket: "your-project.appspot.com",
  messagingSenderId: "123456789012",
  appId: "1:123456789012:web:abcdef123456"
};
```

**Copy these values!** You'll need them in the next step.

---

## Step 4: Enable Firestore Database

1. In the Firebase Console, go to **"Build"** → **"Firestore Database"**
2. Click **"Create database"**
3. Select **"Start in test mode"** (for development)
4. Choose a Cloud Firestore location (closest to your users)
5. Click **"Enable"**

### Test Mode Rules (Development Only)
Test mode allows read/write access without authentication. **This is for development only!**

```
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    match /{document=**} {
      allow read, write: if true;
    }
  }
}
```

**⚠️ Important:** Before deploying to production, update these rules to secure your data!

---

## Step 5: Configure Your App

1. Open the file: `/app/frontend/firebaseConfig.ts`
2. Replace the placeholder values with your Firebase configuration:

```typescript
const firebaseConfig = {
  apiKey: "YOUR_API_KEY",              // Replace with your actual values
  authDomain: "YOUR_PROJECT_ID.firebaseapp.com",
  projectId: "YOUR_PROJECT_ID",
  storageBucket: "YOUR_PROJECT_ID.appspot.com",
  messagingSenderId: "YOUR_MESSAGING_SENDER_ID",
  appId: "YOUR_APP_ID"
};
```

---

## Step 6: Test the App

1. Restart the Expo app:
   ```bash
   sudo supervisorctl restart expo
   ```

2. Open the app on your Android device using Expo Go

3. Fill in the registration form and submit

4. Check Firebase Console → Firestore Database → "users" collection to see your data!

---

## Firestore Data Structure

Registered users are stored in the `users` collection with the following structure:

```json
{
  "name": "John Doe",
  "email": "john@example.com",
  "phone": "1234567890",
  "age": 25,
  "createdAt": "2025-07-15T10:30:00.000Z"
}
```

---

## Production Security (Important!)

Before going to production, update your Firestore Security Rules:

```
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    match /users/{userId} {
      // Only allow creating new users
      allow create: if request.auth == null;
      // Only allow reading own data
      allow read, update, delete: if request.auth != null && request.auth.uid == userId;
    }
  }
}
```

---

## Troubleshooting

### Error: "Failed to register"
- Check that you've replaced all placeholder values in `firebaseConfig.ts`
- Verify your Firebase project has Firestore enabled
- Check browser console for detailed error messages

### Error: "Permission denied"
- Ensure Firestore is in **test mode** during development
- Check Firestore Security Rules in Firebase Console

### Can't see data in Firebase
- Wait a few seconds and refresh the Firestore page
- Check the "users" collection specifically
- Verify your internet connection

---

## Need Help?

- [Firebase Documentation](https://firebase.google.com/docs)
- [Firestore Getting Started](https://firebase.google.com/docs/firestore/quickstart)
- [React Native Firebase](https://rnfirebase.io/)
