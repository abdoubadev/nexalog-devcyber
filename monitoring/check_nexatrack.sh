#!/bin/bash
if response=$(curl -fsS --connect-timeout 3 --max-time 8 --cacert /etc/ssl/certs/nexatrack.crt --resolve nexatrack.nexalog.test:443:10.10.30.10 https://nexatrack.nexalog.test/health) && echo "$response" | grep -q "\"database\":\"OK\""; then
    echo "$(date -Is) [OK] NexaTrack disponible - Base de donnees OK"
    exit 0
else
    echo "$(date -Is) [ALERTE] NexaTrack indisponible ou base de donnees inaccessible"
    exit 1
fi
