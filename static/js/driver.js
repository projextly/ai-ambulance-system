// driver.js - Handles driver GPS, notifications, and trip management

let map, marker, patientMarker, watchId, currentRequestId, patientLat, patientLon;
let routePolyline;
let isTracking = false;
let currentLat, currentLon;
const driver_id = localStorage.getItem('driver_id');

function initDriverDashboard() {
    if(!driver_id) {
        window.location.href = '/driver';
        return;
    }
    const displayId = document.getElementById('display_id');
    if(displayId) displayId.innerText = driver_id;

    loadFeedback();

    // Recover active request from localStorage if present
    const savedRequestId = localStorage.getItem('active_request_id');
    if (savedRequestId) {
        currentRequestId = savedRequestId;
        patientLat = localStorage.getItem('active_patient_lat');
        patientLon = localStorage.getItem('active_patient_lon');
        
        const completeBtn = document.getElementById('completeBtn');
        if(completeBtn) completeBtn.style.display = 'block';
        
        console.log("Recovered active request:", currentRequestId, "at", patientLat, patientLon);
        
        // Update Sidebar Card
        const pCard = document.getElementById('patient-card');
        if(pCard) {
            pCard.style.display = 'block';
            document.getElementById('patient_request_id').innerText = '#' + currentRequestId;
        }

        // Wait a bit for map to initialize if needed
        setTimeout(() => {
            if (patientLat && patientLon) updatePatientMarker(patientLat, patientLon);
        }, 1000);
    }

    // Polling for new requests + Heartbeat
    setInterval(() => {
        // Heartbeat to keep status 'available' even if not moving
        if (isTracking && currentLat && currentLon) {
            fetch('/update_driver_location', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ driver_id, latitude: currentLat, longitude: currentLon })
            });
        }

        // Logic check for active request
        if (!currentRequestId) {
            fetch(`/check_request/${driver_id}?t=${new Date().getTime()}`, { cache: 'no-store' })
            .then(res => res.json())
            .then(data => {
                if (data.status === 'success') {
                    const req = data.request;
                    currentRequestId = req.id;
                    patientLat = req.latitude;
                    patientLon = req.longitude;
                    
                    if (req.status === 'accepted') {
                        // RECOVERY: If already accepted, just restore UI
                        console.log("Recovered mission from server:", currentRequestId);
                        restoreMissionUI();
                    } else {
                        // NEW REQUEST: Show modal
                        const modal = document.getElementById('requestModal');
                        if(modal) {
                            modal.style.display = 'flex';
                            if (navigator.vibrate) navigator.vibrate([200, 100, 200]);
                        }
                    }
                }
            });
        }
    }, 5000);

    // Auto-Offline on close
    window.addEventListener('beforeunload', function() {
        // Send a beacon to mark offline (more reliable than fetch on close)
        const data = JSON.stringify({ driver_id });
        navigator.sendBeacon('/driver_offline', data);
    });
}

function initMap(lat, lon) {
    if (!document.getElementById('map')) return;
    
    // Determine initial theme
    const theme = document.documentElement.getAttribute('data-theme') || 'light';
    const tileUrl = theme === 'dark' 
        ? 'https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png'
        : 'https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png';

    map = L.map('map', {
        zoomControl: false // Custom placement later if needed
    }).setView([lat, lon], 15);
    
    L.tileLayer(tileUrl, {
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>',
        subdomains: 'abcd',
        maxZoom: 20
    }).addTo(map);

    L.control.zoom({ position: 'bottomright' }).addTo(map);

    // Custom Ambulance Icon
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
            </div>
        `,
        iconSize: [40, 40],
        iconAnchor: [20, 20]
    });

    marker = L.marker([lat, lon], { icon: ambulanceIcon }).addTo(map).bindPopup("Your Location").openPopup();

    // Listen for theme changes
    const observer = new MutationObserver((mutations) => {
        mutations.forEach((mutation) => {
            if (mutation.attributeName === 'data-theme') {
                const newTheme = document.documentElement.getAttribute('data-theme');
                updateMapTheme(newTheme);
            }
        });
    });
    observer.observe(document.documentElement, { attributes: true });
}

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

function toggleGPS() {
    const gpsBtn = document.getElementById('gpsBtn');
    if (isTracking) {
        if(watchId) navigator.geolocation.clearWatch(watchId);
        gpsBtn.innerText = "Enable GPS Tracking";
        gpsBtn.style.background = "#10b981";
        isTracking = false;
    } else {
        isTracking = true;
        gpsBtn.innerText = "Stop GPS Tracking";
        gpsBtn.style.background = "#ef4444";
        
        function sendLoc(latitude, longitude) {
            currentLat = latitude;
            currentLon = longitude;
            if (!map) initMap(latitude, longitude);
            else {
                // Smooth marker movement
                marker.setLatLng([latitude, longitude]);
                
                // Redraw route if active
                if (currentRequestId && patientLat && patientLon) {
                    drawRoute();
                }
            }

            fetch('/update_driver_location', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ driver_id, latitude, longitude })
            });

            // Update distance if mission is active
            if (currentRequestId && patientLat && patientLon) {
                const dist = calculateDistance(latitude, longitude, patientLat, patientLon);
                const distEl = document.getElementById('patient_distance');
                if(distEl) distEl.innerText = dist.toFixed(2) + " km";
            }
        }
        
        if (navigator.geolocation) {
            watchId = navigator.geolocation.watchPosition(pos => {
                sendLoc(pos.coords.latitude, pos.coords.longitude);
            }, err => {
                console.warn("GPS Error:", err);
                const gpsBtn = document.getElementById('gpsBtn');
                if(gpsBtn) gpsBtn.innerText = "GPS Blocked - Tap Map to Move";
                sendLoc(28.6140, 77.2095);
            }, { enableHighAccuracy: true, timeout: 5000 });
        } else {
            alert("Geolocation not supported.");
            sendLoc(28.6140, 77.2095);
        }
    }
}

function respondRequest(accepted) {
    if (accepted) {
        if (!currentRequestId) {
            alert("Error: No request ID found. Please refresh.");
            return;
        }
        fetch('/accept_request', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ driver_id, request_id: currentRequestId })
        })
        .then(res => res.json())
        .then(data => {
            if (data.status === 'success') {
                document.getElementById('requestModal').style.display = 'none';
                document.getElementById('completeBtn').style.display = 'block';
                alert("Request accepted. Proceed to patient location.");
                
                // Store active request in localStorage to survive refresh
                localStorage.setItem('active_request_id', currentRequestId);
                localStorage.setItem('active_patient_lat', patientLat);
                localStorage.setItem('active_patient_lon', patientLon);

                const pCard = document.getElementById('patient-card');
                if(pCard) {
                    pCard.style.display = 'block';
                    document.getElementById('patient_request_id').innerText = '#' + currentRequestId;
                }

                updatePatientMarker(patientLat, patientLon);
            } else {
                alert("Failed to accept: " + data.message);
            }
        })
        .catch(err => {
            console.error("Accept error:", err);
            alert("Network error while accepting request.");
        });
    } else {
        document.getElementById('requestModal').style.display = 'none';
        
        // Notify server that driver rejected the request
        fetch('/reject_request', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ driver_id, request_id: currentRequestId })
        }).then(res => res.json())
        .then(data => {
            console.log("Reject response:", data);
            alert("Request rejected. You are now available for other emergencies.");
        });

        currentRequestId = null;
        patientLat = null;
        patientLon = null;
    }
}

function restoreMissionUI() {
    document.getElementById('completeBtn').style.display = 'block';
    
    // Store in localStorage to maintain state on this device
    localStorage.setItem('active_request_id', currentRequestId);
    localStorage.setItem('active_patient_lat', patientLat);
    localStorage.setItem('active_patient_lon', patientLon);

    const pCard = document.getElementById('patient-card');
    if(pCard) {
        pCard.style.display = 'block';
        document.getElementById('patient_request_id').innerText = '#' + currentRequestId;
    }

    if (patientLat && patientLon) updatePatientMarker(patientLat, patientLon);
}

function completeTrip() {
    console.log("Attempting to complete trip for request:", currentRequestId);
    if (!currentRequestId) {
        alert("Error: No active request found to complete.");
        return;
    }

    fetch('/complete_trip', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ driver_id, request_id: currentRequestId })
    })
    .then(res => res.json())
    .then(data => {
        console.log("Complete trip response:", data);
        if (data.status === 'success') {
            alert("Trip completed! You are now available for new requests.");
            document.getElementById('completeBtn').style.display = 'none';
            
            if(patientMarker) {
                map.removeLayer(patientMarker);
                patientMarker = null;
            }

            const pCard = document.getElementById('patient-card');
            if(pCard) pCard.style.display = 'none';

            currentRequestId = null;
            patientLat = null;
            patientLon = null;
            localStorage.removeItem('active_request_id');
            localStorage.removeItem('active_patient_lat');
            localStorage.removeItem('active_patient_lon');
            
            // Clear hospital markers if any
            if(hospitalMarkers.length > 0) {
                hospitalMarkers.forEach(m => map.removeLayer(m));
                hospitalMarkers = [];
                document.getElementById('hospital-list').style.display = "none";
            }

            if(routePolyline) {
                map.removeLayer(routePolyline);
                routePolyline = null;
            }
        } else {
            alert("Error completing trip: " + (data.message || "Unknown error"));
        }
    })
    .catch(err => {
        console.error("Fetch error during completeTrip:", err);
        alert("Network error while completing trip. Please check your connection.");
    });
}


let hospitalMarkers = [];

function findHospital() {
    let searchLat, searchLon;

    if (patientLat && patientLon) {
        searchLat = patientLat;
        searchLon = patientLon;
    } else if (currentLat && currentLon) {
        // Fallback to driver location if requested, but user wants patient location
        // We'll show an alert if no patient location is found but they try to search
        alert("Using your current location. For emergency patient routing, please wait for an active request.");
        searchLat = currentLat;
        searchLon = currentLon;
    } else {
        alert("Please enable GPS or wait for a patient request first.");
        return;
    }

    const hospitalBtn = document.getElementById('hospitalBtn');
    hospitalBtn.innerText = "Searching Patient Area...";
    hospitalBtn.disabled = true;

    // Overpass API Query: Find nodes with amenity=hospital within 10km of search location
    const query = `[out:json];node["amenity"="hospital"](around:10000, ${searchLat}, ${searchLon});out;`;
    const url = `https://overpass-api.de/api/interpreter?data=${encodeURIComponent(query)}`;

    fetch(url)
    .then(res => res.json())
    .then(data => {
        hospitalBtn.innerText = "Find Nearest Hospital";
        hospitalBtn.disabled = false;

        const list = document.getElementById('hospital-list');
        const container = document.getElementById('hospitals-container');
        
        // Clear previous markers and list
        hospitalMarkers.forEach(m => map.removeLayer(m));
        hospitalMarkers = [];
        container.innerHTML = "";

        if (data.elements.length === 0) {
            alert("No hospitals found nearby.");
            list.style.display = "none";
            return;
        }

        list.style.display = "block";
        
        // Sort by distance (estimate)
        const hospitals = data.elements.map(h => {
            const dist = Math.sqrt(Math.pow(h.lat - searchLat, 2) + Math.pow(h.lon - searchLon, 2)) * 111; // Approx km
            return { ...h, distance: dist.toFixed(2) };
        }).sort((a, b) => a.distance - b.distance);

        hospitals.forEach(h => {
            const name = h.tags.name || "Unnamed Hospital";
            
            // Add Marker
            const hMarker = L.marker([h.lat, h.lon], {
                icon: L.icon({
                    iconUrl: '/static/img/hospital_icon.png', // New premium hospital icon
                    iconSize: [32, 32],
                    iconAnchor: [16, 32]
                })
            }).addTo(map).bindPopup(`<b>${name}</b><br>${h.distance} km away`);
            hospitalMarkers.push(hMarker);

            // Add to list
            const item = document.createElement('div');
            item.className = 'hospital-item';
            item.innerHTML = `
                <div class="hospital-name">${name}</div>
                <div class="hospital-dist">${h.distance} km away</div>
            `;
            item.onclick = () => {
                map.setView([h.lat, h.lon], 16);
                hMarker.openPopup();
            };
            container.appendChild(item);
        });

        // Fit map to show all hospitals if any
        if (hospitalMarkers.length > 0) {
            const group = new L.featureGroup([marker, ...hospitalMarkers]);
            map.fitBounds(group.getBounds().pad(0.1));
        }
    })
    .catch(err => {
        console.error("Error fetching hospitals:", err);
        alert("Failed to fetch nearby hospitals. Please try again.");
        hospitalBtn.innerText = "Find Nearest Hospital";
        hospitalBtn.disabled = false;
    });
}

function updatePatientMarker(lat, lon) {
    if (!map) {
        // Map not initialized yet, wait for GPS or manual init
        console.log("Map not ready for patient marker");
        return;
    }

    if (patientMarker) {
        patientMarker.setLatLng([lat, lon]);
    } else {
        const patientIcon = L.divIcon({
            className: 'custom-patient-icon',
            html: `
                <div class="patient-marker-container">
                    <div class="patient-pulse"></div>
                    <div class="patient-icon-inner">
                        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">
                            <path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"/>
                        </svg>
                    </div>
                </div>
            `,
            iconSize: [40, 40],
            iconAnchor: [20, 20]
        });
        patientMarker = L.marker([lat, lon], { icon: patientIcon }).addTo(map)
            .bindPopup("<b>Patient Location</b>").openPopup();
    }

    // Update distance if driver location is known
    if (currentLat && currentLon) {
        const dist = calculateDistance(currentLat, currentLon, lat, lon);
        const distEl = document.getElementById('patient_distance');
        if(distEl) distEl.innerText = dist.toFixed(2) + " km";
    }

    // Adjust view to show both driver and patient with animation
    if (marker) {
        const group = new L.featureGroup([marker, patientMarker]);
        map.flyToBounds(group.getBounds().pad(0.3), {
            duration: 1.5,
            easeLinearity: 0.25
        });
    } else {
        map.flyTo([lat, lon], 15);
    }

    drawRoute();
}

function drawRoute() {
    if (!map || !marker || !patientMarker) return;

    const start = marker.getLatLng();
    const end = patientMarker.getLatLng();

    // Use OSRM API for road-aware routing
    const url = `https://router.project-osrm.org/route/v1/driving/${start.lng},${start.lat};${end.lng},${end.lat}?overview=full&geometries=geojson`;

    fetch(url)
    .then(res => res.json())
    .then(data => {
        if (data.code !== 'Ok' || !data.routes || data.routes.length === 0) {
            console.error("OSRM Routing Error:", data);
            // Fallback to straight line if API fails
            const fallbackPoints = [start, end];
            if (routePolyline) {
                routePolyline.setLatLngs(fallbackPoints);
                routePolyline.setStyle({ color: 'var(--primary)', dashArray: '10, 10' });
            } else {
                routePolyline = L.polyline(fallbackPoints, {
                    color: 'var(--primary)',
                    weight: 4,
                    opacity: 0.6,
                    dashArray: '10, 10',
                    lineJoin: 'round'
                }).addTo(map);
            }
            return;
        }

        const routeCoords = data.routes[0].geometry.coordinates.map(coord => [coord[1], coord[0]]);

        if (routePolyline) {
            routePolyline.setLatLngs(routeCoords);
            routePolyline.setStyle({ color: 'var(--primary)', dashArray: null }); // Solid line for real route
        } else {
            routePolyline = L.polyline(routeCoords, {
                color: 'var(--primary)',
                weight: 6,
                opacity: 0.8,
                lineJoin: 'round'
            }).addTo(map);
        }
    })
    .catch(err => {
        console.error("Fetch error during routing:", err);
    });
}

function calculateDistance(lat1, lon1, lat2, lon2) {
    const R = 6371; // Radius of the earth in km
    const dLat = deg2rad(lat2 - lat1);
    const dLon = deg2rad(lon2 - lon1);
    const a = 
        Math.sin(dLat/2) * Math.sin(dLat/2) +
        Math.cos(deg2rad(lat1)) * Math.cos(deg2rad(lat2)) * 
        Math.sin(dLon/2) * Math.sin(dLon/2); 
    const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1-a)); 
    return R * c; // Distance in km
}

function deg2rad(deg) {
    return deg * (Math.PI/180);
}

function loadFeedback() {
    const feedbackList = document.getElementById('feedback-list');
    if (!feedbackList) return;

    fetch(`/driver_feedback/${driver_id}?t=${new Date().getTime()}`, { cache: 'no-store' })
    .then(res => res.json())
    .then(data => {
        if (data.status === 'success' && data.feedback.length > 0) {
            feedbackList.innerHTML = "";
            data.feedback.forEach(fb => {
                const stars = "⭐".repeat(fb.rating);
                const date = new Date(fb.created_at).toLocaleString();
                const item = document.createElement('div');
                item.className = 'feedback-item';
                item.innerHTML = `
                    <div class="feedback-stars">${stars}</div>
                    <div class="feedback-comment">${fb.comment || "No comment provided"}</div>
                    <div class="feedback-date">${date}</div>
                `;
                feedbackList.appendChild(item);
            });
        } else {
            feedbackList.innerHTML = '<p style="font-size: 0.8125rem; color: var(--text-light); text-align: center; padding: 20px;">No feedback yet</p>';
        }
    })
    .catch(err => {
        console.error("Error loading feedback:", err);
        feedbackList.innerHTML = '<p style="font-size: 0.8125rem; color: var(--text-light); text-align: center; padding: 20px;">Failed to load feedback</p>';
    });
}