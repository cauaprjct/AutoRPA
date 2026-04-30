# Self-signed SSL certificates

This directory should contain `server.crt` and `server.key` for SSL/TLS termination at Nginx.

## Quick start — generate self-signed certs (development/staging only)

**Linux/macOS/WSL:**
```bash
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout server.key -out server.crt \
  -subj "/CN=autorpa.local"
```

**Windows PowerShell:**
```powershell
$cert = New-SelfSignedCertificate -DnsName "autorpa.local" `
  -CertStoreLocation "cert:\LocalMachine\My" `
  -KeyAlgorithm RSA -KeyLength 2048
$pwd = ConvertTo-SecureString -String "changeme" -Force -AsPlainText
Export-PfxCertificate -Cert $cert -FilePath ".\server.pfx" -Password $pwd
# Then convert .pfx -> .crt + .key with openssl
```

## Production — Let's Encrypt

For real production, replace the self-signed certs with Let's Encrypt:

```bash
docker run --rm -v "$(pwd)/certbot:/etc/letsencrypt" certbot/certbot certonly \
  --standalone -d yourdomain.com -d www.yourdomain.com \
  --email admin@yourdomain.com --agree-tos --non-interactive
```

Then mount the resulting `fullchain.pem` as `server.crt` and `privkey.pem` as `server.key`.

⚠️ **Never commit real production keys to version control.**
