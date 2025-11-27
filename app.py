from flask import Flask, render_template, request, jsonify
import socket
import urllib.request
import json

app = Flask(__name__)

def get_ip_info(ip):
    try:
        # Use ip-api.com for demo purposes. In production, use a paid service or local DB.
        with urllib.request.urlopen(f'http://ip-api.com/json/{ip}', timeout=5) as url:
            data = json.loads(url.read().decode())
            if data.get('status') == 'fail':
                return {}
            return data
    except Exception as e:
        print(f"Error fetching IP info: {e}")
        return {}

def get_client_ip():
    if request.environ.get('HTTP_CF_CONNECTING_IPV6'):
        return request.environ.get('HTTP_CF_CONNECTING_IPV6')
    elif request.environ.get('HTTP_X_FORWARDED_FOR'):
        return request.environ['HTTP_X_FORWARDED_FOR'].split(',')[0]
    else:
        return request.remote_addr

@app.route("/", methods=["GET"])
def get_my_ip():
    real_ip = get_client_ip()

    # Fetch extended info
    ip_info = get_ip_info(real_ip)

    try:
        ip_hostname = socket.gethostbyaddr(real_ip)[0]
    except:
        ip_hostname = "No reverse DNS for IP"

    # Map ip-api fields to our template fields
    context = {
        'ip': real_ip,
        'hostname': ip_hostname,
        'country': ip_info.get('country', 'Unknown'),
        'city': ip_info.get('city', 'Unknown'),
        'region': ip_info.get('regionName', 'Unknown'),
        'postalCode': ip_info.get('zip', 'Unknown'),
        'latitude': ip_info.get('lat', 0.0),
        'longitude': ip_info.get('lon', 0.0),
        'isp': ip_info.get('isp', 'Unknown'),
        'organization': ip_info.get('org', 'Unknown'),
        'asn': ip_info.get('as', 'Unknown'),
        'timezone': ip_info.get('timezone', 'Unknown')
    }

    return render_template('ip_new.html', **context)

@app.route("/api", methods=["GET"])
def get_my_ip_api():
    real_ip = get_client_ip()
    ip_info = get_ip_info(real_ip)

    try:
        ip_hostname = socket.gethostbyaddr(real_ip)[0]
    except:
        ip_hostname = "no_rdns_for_ip"

    return_data = {
        'ip': real_ip,
        'hostname': ip_hostname,
        'country': ip_info.get('country'),
        'city': ip_info.get('city'),
        'region': ip_info.get('regionName'),
        'postalCode': ip_info.get('zip'),
        'location': {
            'latitude': ip_info.get('lat'),
            'longitude': ip_info.get('lon')
        },
        'isp': ip_info.get('isp'),
        'organization': ip_info.get('org'),
        'asn': ip_info.get('as'),
        'timezone': ip_info.get('timezone')
    }
    
    try:
        if request.environ.get('HTTP_DNT'):
             return_data['do_not_track'] = 'true'
        else:
             return_data['do_not_track'] = 'false'
    except:
        return_data['do_not_track'] = 'unknown'

    try:
        return_data['user_agent'] = request.environ.get('HTTP_USER_AGENT', 'unknown')
    except:
        return_data['user_agent'] = "unknown"

    return jsonify(return_data), 200

if __name__ == '__main__':
    app.run()
