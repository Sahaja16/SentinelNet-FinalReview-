# SentinelNet Representative Demonstration Scenarios
DEMO_TARGETS = [
    # BENIGN TARGETS
    {
        'name': 'Benign Search Portal',
        'url': 'https://www.google.com',
        'category': 'BENIGN',
        'description': 'Standard high-reputation domain; executes both static ML and dynamic sandbox validation.'
    },
    {
        'name': 'Benign Reference Encyclopedia',
        'url': 'https://www.wikipedia.org',
        'category': 'BENIGN',
        'description': 'Verified benign information portal; confirms standard web telemetry without threats.'
    },
    {
        'name': 'Benign E-Commerce Domain',
        'url': 'https://www.amazon.com',
        'category': 'BENIGN',
        'description': 'Established domain demonstrating standard lexical profile and benign sandbox interaction.'
    },
    {
        'name': 'Benign Example Specification Domain',
        'url': 'https://example.com',
        'category': 'BENIGN',
        'description': 'Minimalist IANA example domain; validates clean DOM and sub-second execution.'
    },

    # CONTROLLED DYNAMIC TESTS
    {
        'name': 'Controlled Post Form Inspection',
        'url': 'https://httpbin.org/forms/post',
        'category': 'CONTROLLED DYNAMIC',
        'description': 'Controlled test endpoint containing active HTML forms, inputs, and submission actions.'
    },
    {
        'name': 'Controlled HTML Payload',
        'url': 'https://httpbin.org/html',
        'category': 'CONTROLLED DYNAMIC',
        'description': 'Controlled HTML document verifying DOM rendering, script detection, and visual capture.'
    },
    {
        'name': 'Controlled Single-Hop Redirect',
        'url': 'https://httpbin.org/redirect/1',
        'category': 'CONTROLLED DYNAMIC',
        'description': 'Controlled 302 redirect verifying multi-hop navigation tracking.'
    },
    {
        'name': 'Controlled Multi-Hop Redirect Chain',
        'url': 'https://httpbin.org/redirect/5',
        'category': 'CONTROLLED DYNAMIC',
        'description': 'Controlled 5-hop redirect sequence confirming full redirect chain extraction.'
    },

    # SAFE SYNTHETIC PHISHING-STYLE TESTS
    {
        'name': 'Synthetic Credential Harvester',
        'url': 'http://paypa1-secure-login.verify-account.com/signin',
        'category': 'MALICIOUS',
        'description': 'Safe synthetic homoglyph URL with credential harvesting tokens; triggers Evidence Agent preparation.'
    },
    {
        'name': 'Synthetic Brand Impersonation',
        'url': 'http://amaz0n-account-update.security-check.tk/login',
        'category': 'MALICIOUS',
        'description': 'Safe synthetic typosquat targeting e-commerce credentials; verifies malicious evidence fusion.'
    }
]

