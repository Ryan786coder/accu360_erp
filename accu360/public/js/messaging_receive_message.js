//importScripts('https://www.gstatic.com/firebasejs/9.21.0/firebase-app-compat.js');
//importScripts('https://www.gstatic.com/firebasejs/9.21.0/firebase-messaging-compat.js');


 const firebaseConfig = {
    apiKey: "AIzaSyCCtcLzGRHLRzBYi2gWElRVTGmpBdBrHxM",
    authDomain: "accu360-fcm.firebaseapp.com",
    projectId: "accu360-fcm",
    storageBucket: "accu360-fcm.appspot.com",
    messagingSenderId: "475404993564",
    appId: "1:475404993564:web:dda547e15af3539d378bd9",
    measurementId: "G-4HCC3S7PXB"
  };


   firebase.initializeApp(firebaseConfig);

// Retrieve firebase messaging
const messaging = firebase.messaging();

messaging.onMessage(function(payload) {
console.log('Received foreground message ', payload);

const notificationTitle = payload.notification.title;
const notificationOptions = {
body: payload.notification.body,
icon: '/icon.png'
};

if (Notification.permission === "granted") {
        // If it's okay let's create a notification
        var notification = new Notification(notificationTitle,notificationOptions);
       /* notification.onclick = function(event) {
            event.preventDefault(); // prevent the browser from focusing the Notification's tab
            window.open(payload.notification.click_action , '_blank');
            notification.close();
        }*/
    }
//self.registration.showNotification(notificationTitle,
//notificationOptions);
});



