import joblib
from feature_extractor import extract_features, features_to_row

# Load the retrained v2 model + related files
model = joblib.load('phishing_model_v2.pkl')
le = joblib.load('label_encoder_v2.pkl')

def check_url(url):
    features = extract_features(url)
    row = features_to_row(features)

    prediction = model.predict([row])
    probability = model.predict_proba([row])

    label = le.inverse_transform(prediction)[0]
    benign_prob = round(probability[0][0], 4)
    phishing_prob = round(probability[0][1], 4)

    print(f"URL: {url}")
    print(f"  Prediction: {label}")
    print(f"  Benign probability: {benign_prob}")
    print(f"  Phishing probability: {phishing_prob}")
    print(f"  Initial risk score: {phishing_prob}")
    print()


if __name__ == "__main__":
    test_urls = [
    "http://paypa1-secure-login.verify-account.com/signin",
    "http://192.168.45.22/apple-id/verify",
    "http://amaz0n-account-update.security-check.tk/login",
    "http://bit.ly/3xK9zQp",
    "http://www.bankofamerica.com.secure-verify-login.info/",
    "http://microsoft-support-alert.com/verify?user=account&confirm=true",
]

    for url in test_urls:
        check_url(url)