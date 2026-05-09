// patient.js - Handles patient request, map, and tracking

let map, marker, lat, lon, trackingInterval, routePolyline;

function initRequestPage() {
    if (!document.getElementById('map')) return;

    function setupMap(initLat, initLon, isFallback) {
        lat = initLat;
        lon = initLon;
        if (!map) {
            const theme = document.documentElement.getAttribute('data-theme') || 'light';
            const tileUrl = theme === 'dark' 
                ? 'https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png'
                : 'https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png';

            map = L.map('map', { zoomControl: false }).setView([lat, lon], 15);
            L.tileLayer(tileUrl, {
                attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>',
                subdomains: 'abcd',
                maxZoom: 20
            }).addTo(map);
            L.control.zoom({ position: 'bottomright' }).addTo(map);

            // Theme observer
            const observer = new MutationObserver((mutations) => {
                mutations.forEach((mutation) => {
                    if (mutation.attributeName === 'data-theme') {
                        const newTheme = document.documentElement.getAttribute('data-theme');
                        updateMapTheme(newTheme);
                    }
                });
            });
            observer.observe(document.documentElement, { attributes: true });
        } else {
            map.flyTo([lat, lon], 15);
        }
        if (marker) map.removeLayer(marker);
        marker = L.marker([lat, lon], {draggable: true}).addTo(map)
            .bindPopup(isFallback ? "<b>GPS Blocked!</b><br>Please TAP THE MAP or DRAG this pin to your real location!" : "You are here").openPopup();
        
        if (isFallback) {
            // Add a temporary hint to the status div
            const statusDiv = document.getElementById('status');
            if (statusDiv) statusDiv.innerHTML = "<span style='color: #f59e0b;'>📍 Please tap the map to set your location</span>";
        }
        
        marker.on('dragend', function(e) {
            lat = marker.getLatLng().lat;
            lon = marker.getLatLng().lng;
        });
        map.on('click', function(e) {
            lat = e.latlng.lat;
            lon = e.latlng.lng;
            marker.setLatLng(e.latlng);
        });
    }

    if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(pos => {
            setupMap(pos.coords.latitude, pos.coords.longitude, false);
        }, err => {
            console.warn("GPS Error:", err);
            setupMap(28.6139, 77.2090, true); 
        }, { timeout: 10000, enableHighAccuracy: true });
    } else {
        alert("Geolocation not supported. Please TAP THE MAP to set your location.");
        setupMap(28.6139, 77.2090, true);
    }
}

function requestAmbulance() {
    if (!lat || !lon) return alert("Waiting for GPS signal...");

    const reqBtn = document.getElementById('reqBtn');
    const statusDiv = document.getElementById('status');
    reqBtn.disabled = true;
    statusDiv.innerText = "Sending request to nearby ambulances...";

    fetch('/request_ambulance', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ latitude: lat, longitude: lon })
    })
    .then(res => res.json())
    .then(data => {
        if (data.status === 'success') {
            localStorage.setItem('assigned_driver_id', data.driver_id);
            localStorage.setItem('driver_mobile', data.mobile_number);
            localStorage.setItem('current_request_id', data.request_id);
            localStorage.setItem('patient_lat', lat);
            localStorage.setItem('patient_lon', lon);
            alert("Ambulance Assigned! Tracking now...");
            window.location.href = '/tracking';
        } else {
            alert(data.message);
            reqBtn.disabled = false;
            statusDiv.innerText = "";
        }
    });
}

// Tracking logic
let ambulanceMarker;
const ambulanceIcon = L.divIcon({
    className: 'custom-ambulance-icon',
    html: `
        <div class="ambulance-marker-container">
            <div class="ambulance-icon-inner">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                    <rect x="1" y="3" width="15" height="13" rx="2" ry="2"/>
                    <path d="M16 8h4l3 5v4h-7V8z"/>
                    <circle cx="5.5" cy="18.5" r="2.5"/>
                    <circle cx="18.5" cy="18.5" r="2.5"/>
                </svg>
            </div>
            <div class="ambulance-pulse"></div>
        </div>
    `,
    iconSize: [40, 40],
    iconAnchor: [20, 20]
});

function updateMapTheme(theme) {
    if (!map) return;
    const tileUrl = theme === 'dark' 
        ? 'https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png'
        : 'https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png';
    
    map.eachLayer(layer => {
        if (layer instanceof L.TileLayer) {
            map.removeLayer(layer);
        }
    });

    L.tileLayer(tileUrl, {
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>',
        subdomains: 'abcd',
        maxZoom: 20
    }).addTo(map);
}

function initTrackingPage() {
    const driver_id = localStorage.getItem('assigned_driver_id');
    const patient_lat = parseFloat(localStorage.getItem('patient_lat'));
    const patient_lon = parseFloat(localStorage.getItem('patient_lon'));

    if (!driver_id || isNaN(patient_lat)) {
        alert("No active assignment found.");
        window.location.href = '/';
        return;
    }
    
    const displayId = document.getElementById('driver_id_display');
    if(displayId) displayId.innerText = driver_id;

    const theme = document.documentElement.getAttribute('data-theme') || 'light';
    const tileUrl = theme === 'dark' 
        ? 'https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png'
        : 'https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png';

    map = L.map('map', { zoomControl: false }).setView([patient_lat, patient_lon], 14);
    L.tileLayer(tileUrl, {
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>',
        subdomains: 'abcd',
        maxZoom: 20
    }).addTo(map);
    L.control.zoom({ position: 'bottomright' }).addTo(map);

    // Theme observer
    const observer = new MutationObserver((mutations) => {
        mutations.forEach((mutation) => {
            if (mutation.attributeName === 'data-theme') {
                const newTheme = document.documentElement.getAttribute('data-theme');
                updateMapTheme(newTheme);
            }
        });
    });
    observer.observe(document.documentElement, { attributes: true });

    marker = L.marker([patient_lat, patient_lon]).addTo(map).bindPopup("Your Location").openPopup();

    function updateTracking() {
        // 1. Update Driver Location
        fetch(`/driver_location/${driver_id}?t=${new Date().getTime()}`, { cache: 'no-store' })
        .then(res => res.json())
        .then(data => {
            if (data && data.latitude != null) {
                const aLat = data.latitude;
                const aLon = data.longitude;

                if (!ambulanceMarker) {
                    ambulanceMarker = L.marker([aLat, aLon], { icon: ambulanceIcon }).addTo(map).bindPopup("Ambulance #"+driver_id);
                } else {
                    ambulanceMarker.setLatLng([aLat, aLon]);
                }
                
                const bounds = L.latLngBounds([marker.getLatLng(), ambulanceMarker.getLatLng()]);
                map.flyToBounds(bounds, { padding: [50, 50], duration: 1 });

                drawRoute();
            }
        }).catch(err => console.error("Error fetching driver location:", err));

        // 2. Check Trip Status
        const requestId = localStorage.getItem('current_request_id');
        if (requestId) {
            fetch(`/request_status/${requestId}?t=${new Date().getTime()}`, { cache: 'no-store' })
            .then(res => res.json())
            .then(data => {
                const statusDiv = document.getElementById('status');
                if (data.status === 'assigned') {
                    statusDiv.innerText = "Waiting for driver to accept...";
                    statusDiv.style.color = "#f59e0b";
                } else if (data.status === 'accepted') {
                    statusDiv.innerHTML = "Ambulance is on the way! <br> Driver Mobile: <b>" + localStorage.getItem('driver_mobile') + "</b>";
                    statusDiv.style.color = "#10b981";
                } else if (data.status === 'completed') {
                    clearInterval(trackingInterval);
                    document.getElementById('completionModal').style.display = 'flex';
                }
            }).catch(err => console.error("Error fetching trip status:", err));
        }
    }

    trackingInterval = setInterval(updateTracking, 5000);
    updateTracking();
}

function drawRoute() {
    if (!map || !marker || !ambulanceMarker) return;

    const start = marker.getLatLng();
    const end = ambulanceMarker.getLatLng();

    // Use OSRM API for road-aware routing
    const url = `https://router.project-osrm.org/route/v1/driving/${start.lng},${start.lat};${end.lng},${end.lat}?overview=full&geometries=geojson`;

    fetch(url)
    .then(res => res.json())
    .then(data => {
        if (data.code !== 'Ok' || !data.routes || data.routes.length === 0) {
            // Fallback
            if (routePolyline) routePolyline.setLatLngs([start, end]);
            else routePolyline = L.polyline([start, end], { color: '#2563eb', dashArray: '10, 10' }).addTo(map);
            return;
        }

        const routeCoords = data.routes[0].geometry.coordinates.map(coord => [coord[1], coord[0]]);

        if (routePolyline) {
            routePolyline.setLatLngs(routeCoords);
            routePolyline.setStyle({ color: '#2563eb', dashArray: null });
        } else {
            routePolyline = L.polyline(routeCoords, {
                color: '#2563eb',
                weight: 6,
                opacity: 0.8,
                lineJoin: 'round'
            }).addTo(map);
        }
    })
    .catch(err => console.error("Routing error:", err));
}

function submitFeedback() {
    const requestId = localStorage.getItem('current_request_id');
    const driverId = localStorage.getItem('assigned_driver_id');
    const ratingInput = document.querySelector('input[name="rating"]:checked');
    const comment = document.getElementById('feedback-comment').value;

    if (!ratingInput) {
        alert("Please select a rating before submitting!");
        return;
    }

    const rating = ratingInput.value;
    const submitBtn = document.getElementById('submitFeedbackBtn');
    submitBtn.disabled = true;
    submitBtn.innerText = "Submitting...";

    fetch('/submit_feedback', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            request_id: requestId,
            driver_id: driverId,
            rating: rating,
            comment: comment
        })
    })
    .then(res => res.json())
    .then(data => {
        if (data.status === 'success') {
            alert("Thank you for your feedback!");
            returnHome();
        } else {
            alert("Error submitting feedback. Redirecting home...");
            returnHome();
        }
    })
    .catch(err => {
        console.error("Feedback error:", err);
        returnHome();
    });
}

function returnHome() {
    localStorage.removeItem('assigned_driver_id');
    localStorage.removeItem('driver_mobile');
    localStorage.removeItem('current_request_id');
    localStorage.removeItem('patient_lat');
    localStorage.removeItem('patient_lon');
    window.location.href = '/';
}