/**
 * Import function triggers from their respective submodules:
 *
 * const {onCall} = require("firebase-functions/v2/https");
 * const {onDocumentWritten} = require("firebase-functions/v2/firestore");
 *
 * See a full list of supported triggers at https://firebase.google.com/docs/functions
 */

const functions = require("firebase-functions");
const admin = require("firebase-admin");
admin.initializeApp();

exports.notifyPumpStatusChange = functions.database.ref("/SmartIrrigation/PumpStatus")
    .onUpdate(async (change, context) => {
        const after = change.after.val();
        const payload = {
            notification: {
                title: "Pump Status Changed",
                body: `Pump is now ${after == 1 ? "ON" : "OFF"}.`,
            }
        };

        const tokensSnapshot = await admin.database().ref("/users/fcm_tokens").once("value");
        const tokens = Object.values(tokensSnapshot.val() || {});

        if (tokens.length > 0) {
            return admin.messaging().sendToDevice(tokens, payload);
        }
        return null;
    });


// Create and deploy your first functions
// https://firebase.google.com/docs/functions/get-started

// exports.helloWorld = onRequest((request, response) => {
//   logger.info("Hello logs!", {structuredData: true});
//   response.send("Hello from Firebase!");
// });
