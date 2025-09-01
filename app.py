from flask import Flask, render_template, request, jsonify
import re
import urllib.parse
from datetime import datetime

app = Flask(__name__)

class PhishingDetector:
    def __init__(self):
        # Common phishing indicators
        self.suspicious_keywords = [
            'secure', 'account', 'update', 'confirm', 'verify', 'login',
            'signin', 'banking', 'paypal', 'amazon', 'microsoft', 'apple',
            'google', 'facebook', 'urgent', 'suspended', 'limited', 'security'
        ]

        # Dangerous domain extensions
        self.suspicious_tlds = ['.tk', '.ml', '.ga', '.cf', '.uy', '.pe']
        
    def analyze_url(self, url):
        """Analyze URL and return risk percentage with details"""
        try:
            if not url.startswith(('http://', 'https://')):
                url = 'http://' + url
                
            parsed_url = urllib.parse.urlparse(url)
            domain = parsed_url.netloc.lower()
            path = parsed_url.path.lower()
            query = parsed_url.query.lower()
            
            risk_score = 0
            indicators = []
            
            # Check domain length (longer domains are often suspicious)
            if len(domain) > 30:
                risk_score += 15
                indicators.append("Domain length is suspiciously long")
            
            # Check for multiple subdomains
            subdomain_count = domain.count('.') - 1
            if subdomain_count > 3:
                risk_score += 20
                indicators.append(f"Multiple subdomains detected ({subdomain_count})")
            
            # Check for suspicious keywords in domain
            for keyword in self.suspicious_keywords:
                if keyword in domain:
                    risk_score += 10
                    indicators.append(f"Suspicious keyword '{keyword}' found in domain")
            
            # Check for suspicious TLD
            for tld in self.suspicious_tlds:
                if domain.endswith(tld):
                    risk_score += 25
                    indicators.append(f"Suspicious top-level domain: {tld}")
            
            # Check for IP address instead of domain
            ip_pattern = r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b'
            if re.search(ip_pattern, domain):
                risk_score += 40
                indicators.append("Using IP address instead of domain name")
            
            # Check for URL shorteners (common in phishing)
            shorteners = ['bit.ly', 'tinyurl', 't.co', 'goo.gl', 'ow.ly']
            if any(shortener in domain for shortener in shorteners):
                risk_score += 15
                indicators.append("URL shortener detected")
            
            # Check for suspicious characters
            suspicious_chars = ['-', '_', '~']
            char_count = sum(domain.count(char) for char in suspicious_chars)
            if char_count > 4:
                risk_score += 10
                indicators.append("Multiple suspicious characters in domain")
            
            # Check for HTTPS
            if parsed_url.scheme != 'https':
                risk_score += 20
                indicators.append("Not using secure HTTPS protocol")
            
            # Check path for suspicious patterns
            if len(path) > 100:
                risk_score += 10
                indicators.append("Unusually long URL path")
            
            # Check for suspicious query parameters
            if 'redirect' in query or 'url=' in query:
                risk_score += 15
                indicators.append("Suspicious redirect parameters detected")
            
            # Cap risk score at 100
            risk_score = min(risk_score, 100)
            
            # Determine risk level
            if risk_score >= 70:
                risk_level = "High Risk - Likely Phishing"
                color = "danger"
            elif risk_score >= 40:
                risk_level = "Medium Risk - Suspicious"
                color = "warning"
            elif risk_score >= 20:
                risk_level = "Low Risk - Some Concerns"
                color = "info"
            else:
                risk_level = "Low Risk - Appears Safe"
                color = "success"
            
            if not indicators:
                indicators.append("No major suspicious indicators found")
            
            return {
                'risk_score': risk_score,
                'risk_level': risk_level,
                'color': color,
                'indicators': indicators,
                'domain': domain,
                'protocol': parsed_url.scheme,
                'analysis_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            
        except Exception as e:
            return {
                'error': f"Error analyzing URL: {str(e)}",
                'risk_score': 0,
                'risk_level': "Analysis Failed",
                'color': "secondary",
                'indicators': ["Unable to analyze URL"],
                'domain': "Unknown",
                'protocol': "Unknown",
                'analysis_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }

detector = PhishingDetector()

# Homepage dikhata hai
@app.route('/')
def index():
    return render_template('index.html')

# URL analysis karta hai
@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.get_json()
    url = data.get('url', '').strip()
    
    if not url:
        return jsonify({'error': 'URL is required'}), 400
    
    result = detector.analyze_url(url)
    return jsonify(result)

if __name__ == '__main__':
      app.run(debug=True)