/* Digital Gram Panchayat Intelligence System (DGPIS) Frontend Interactions */

// Debounce helper for keyup triggers
function debounce(func, wait) {
    let timeout;
    return function(...args) {
        clearTimeout(timeout);
        timeout = setTimeout(() => func.apply(this, args), wait);
    };
}

// Global VDI Line Chart initialization using Chart.js
function renderVDIChart(canvasId) {
    const canvas = document.getElementById(canvasId);
    if (!canvas) return;

    fetch('/api/vdi_data')
        .then(res => res.json())
        .then(res => {
            if (!res.success) {
                console.error("VDI data fetch failed", res.error);
                return;
            }

            // Check if there is no data or if all scores are empty
            const hasNoScores = !res.data || res.data.length === 0 || res.data.every(ward => !ward.scores || ward.scores.length === 0);
            if (hasNoScores) {
                const parent = canvas.parentElement;
                if (parent) {
                    parent.innerHTML = `
                        <div class="d-flex flex-column align-items-center justify-content-center h-100 text-center text-muted py-4" style="min-height: 250px;">
                            <i class="fa-solid fa-chart-line fs-2 mb-2"></i>
                            <p class="mb-0">No records available</p>
                        </div>
                    `;
                }
                return;
            }

            const ctx = canvas.getContext('2d');
            const datasets = [];

            // Preset distinct colors for the 5 wards
            const colors = [
                { border: '#3b82f6', bg: 'rgba(59, 130, 246, 0.1)' },
                { border: '#10b981', bg: 'rgba(16, 185, 129, 0.1)' },
                { border: '#a855f7', bg: 'rgba(168, 85, 247, 0.1)' },
                { border: '#f59e0b', bg: 'rgba(245, 158, 11, 0.1)' },
                { border: '#ec4899', bg: 'rgba(236, 72, 153, 0.1)' }
            ];

            let labels = [];

            res.data.forEach((ward, index) => {
                const color = colors[index % colors.length];
                
                // We assume all wards have same years layout, get labels from first ward
                if (index === 0) {
                    labels = ward.years.map(y => y >= 2027 ? `${y} (AI Forecast)` : y);
                }

                // Differentiate historical line from forecast using dashed styling
                // For simplicity, we can draw a single line where historical segments are solid and forecast are dashed
                // But standard Chart.js allows segment custom styling.
                datasets.push({
                    label: ward.ward_name,
                    data: ward.scores,
                    borderColor: color.border,
                    backgroundColor: color.bg,
                    borderWidth: 3,
                    fill: false,
                    tension: 0.3,
                    pointRadius: 5,
                    pointHoverRadius: 7,
                    segment: {
                        borderDash: ctx => ctx.p0.parsed.x >= (ward.history_len - 1) ? [6, 6] : undefined
                    }
                });
            });

            new Chart(ctx, {
                type: 'line',
                data: {
                    labels: labels,
                    datasets: datasets
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            labels: {
                                color: '#94a3b8',
                                font: { family: 'Outfit', size: 12 }
                            }
                        },
                        tooltip: {
                            callbacks: {
                                label: function(context) {
                                    return `${context.dataset.label}: VDI Index = ${context.raw}`;
                                }
                            }
                        }
                    },
                    scales: {
                        x: {
                            grid: { color: 'rgba(255, 255, 255, 0.05)' },
                            ticks: { color: '#94a3b8' }
                        },
                        y: {
                            min: 40,
                            max: 100,
                            grid: { color: 'rgba(255, 255, 255, 0.05)' },
                            ticks: { color: '#94a3b8' }
                        }
                    }
                }
            });
        });
}

// Leaflet GIS Map Infrastructure visualizer
function initGISMap(mapId, lat, lng, zoom, activeRoleId) {
    const mapContainer = document.getElementById(mapId);
    if (!mapContainer) return;

    // Initialize Leaflet Map
    const map = L.map(mapId).setView([lat, lng], zoom);

    // Add Dark Mode OSM tiles style using CartoDB Dark Matter
    L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>',
        subdomains: 'abcd',
        maxZoom: 20
    }).addTo(map);

    // Custom Layer groups
    const complaintsLayer = L.layerGroup().addTo(map);
    const waterLayer = L.layerGroup().addTo(map);
    const lightsLayer = L.layerGroup().addTo(map);
    const roadsLayer = L.layerGroup().addTo(map);

    // Fetch and draw layers
    fetch('/api/gis_infrastructure')
        .then(res => res.json())
        .then(res => {
            if (!res.success) return;

            // 1. Draw complaints
            res.complaints.forEach(c => {
                // Color code by priority
                let markerColor = '#10b981'; // green (Low)
                if (c.priority === 'High') markerColor = '#f43f5e'; // red
                else if (c.priority === 'Medium') markerColor = '#f97316'; // orange

                const marker = L.circleMarker([c.latitude, c.longitude], {
                    radius: 8,
                    fillColor: markerColor,
                    color: '#fff',
                    weight: 1.5,
                    fillOpacity: 0.8
                });

                const popupHTML = `
                    <div style="font-family: 'Inter', sans-serif;">
                        <h6 style="color: ${markerColor}; font-weight: 700; margin-bottom: 4px;">[${c.priority} Priority] ${c.category}</h6>
                        <p style="margin: 0; font-size: 0.85rem; color: #f8fafc;">${c.description}</p>
                        <hr style="margin: 8px 0; border-color: rgba(255,255,255,0.15)">
                        <div style="font-size: 0.75rem; color: #94a3b8;">
                            <b>Status:</b> ${c.status}<br>
                            <b>Filed by:</b> ${c.citizen}
                        </div>
                    </div>
                `;
                marker.bindPopup(popupHTML);
                complaintsLayer.addLayer(marker);
            });

            // 1.5. Draw Water Tanks from assets
            if (res.assets) {
                res.assets.forEach(asset => {
                    if (asset.category === 'Water Tank') {
                        const marker = L.circleMarker([asset.latitude, asset.longitude], {
                            radius: 8,
                            fillColor: '#0ea5e9', // Blue
                            color: '#fff',
                            weight: 1.5,
                            fillOpacity: 0.9
                        });

                        const popupHTML = `
                            <div style="font-family: 'Inter', sans-serif;">
                                <h6 style="color: #0ea5e9; font-weight:700; margin-bottom: 4px;">Municipal Water Tank</h6>
                                <b>Name:</b> ${asset.asset_name}<br>
                                <b>Condition Score:</b> ${asset.condition_score}/10<br>
                                <b>Installation Date:</b> ${asset.installation_date}
                            </div>
                        `;
                        marker.bindPopup(popupHTML);
                        waterLayer.addLayer(marker);
                    }
                });
            }

            // 2. Draw Street lights
            res.lights.forEach(light => {
                const isWorking = light.status === 'Working';
                const markerColor = isWorking ? '#eab308' : '#64748b'; // yellow vs slate

                const marker = L.circleMarker([light.latitude, light.longitude], {
                    radius: 6,
                    fillColor: markerColor,
                    color: isWorking ? '#fff' : '#000',
                    weight: 1,
                    fillOpacity: 0.9
                });

                const popupHTML = `
                    <div>
                        <h6 style="color: #eab308; font-weight:700;">Street Light Grid</h6>
                        <b>ID:</b> ${light.street_light_id}<br>
                        <b>Status:</b> ${light.status}<br>
                        <b>Repair Status:</b> ${light.repair_status}
                    </div>
                `;
                marker.bindPopup(popupHTML);
                lightsLayer.addLayer(marker);
            });

            // 3. Draw Roads Condition
            res.roads.forEach(road => {
                // Pin markers or simple shapes
                let roadColor = '#10b981'; // Green
                if (road.condition_score <= 4) roadColor = '#f43f5e'; // Red
                else if (road.condition_score <= 7) roadColor = '#f97316'; // Orange

                const marker = L.circleMarker([road.latitude, road.longitude], {
                    radius: 7,
                    fillColor: roadColor,
                    color: '#fff',
                    weight: 1,
                    fillOpacity: 0.85
                });

                const popupHTML = `
                    <div>
                        <h6 style="color: ${roadColor}; font-weight:700;">Road Monitoring</h6>
                        <b>Road:</b> ${road.road_name}<br>
                        <b>Condition Score:</b> ${road.condition_score}/10<br>
                        <b>Damage:</b> ${road.damage_type}<br>
                        <b>Repair Status:</b> ${road.repair_status}
                    </div>
                `;
                marker.bindPopup(popupHTML);
                roadsLayer.addLayer(marker);
            });

            // If Citizen panel: allow clicking map to auto-fill Lat/Long inputs
            if (activeRoleId === 'Citizen') {
                const clickPin = L.marker([lat, lng], { draggable: true }).addTo(map);
                
                clickPin.on('dragend', function(e) {
                    const position = clickPin.getLatLng();
                    document.getElementById('lat-input').value = position.lat.toFixed(6);
                    document.getElementById('lng-input').value = position.lng.toFixed(6);
                });

                map.on('click', function(e) {
                    clickPin.setLatLng(e.latlng);
                    document.getElementById('lat-input').value = e.latlng.lat.toFixed(6);
                    document.getElementById('lng-input').value = e.latlng.lng.toFixed(6);
                });
            }
        });

    // Layer selection overlays controls
    const overlays = {
        "Complaints": complaintsLayer,
        "Water Tank Locations": waterLayer,
        "Street Lights Grid": lightsLayer,
        "Road Health Grids": roadsLayer
    };
    L.control.layers(null, overlays, { collapsed: false }).addTo(map);
}

// Real-time AI Priority Prediction Listener setup
function bindAIPriorityListener(textareaId, badgeId) {
    const area = document.getElementById(textareaId);
    const badge = document.getElementById(badgeId);

    if (!area || !badge) return;

    const queryPredictor = () => {
        const desc = area.value.trim();
        if (desc.length < 8) {
            badge.style.display = 'none';
            return;
        }

        fetch('/api/predict_priority', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ description: desc })
        })
        .then(res => res.json())
        .then(res => {
            if (res.success) {
                badge.innerText = `AI Priority Prediction: ${res.priority}`;
                badge.className = `badge ${res.badge_class} fade-in`;
                badge.style.display = 'inline-block';
            }
        });
    };

    area.addEventListener('keyup', debounce(queryPredictor, 350));
}

// Water supply shortage risk evaluation widget trigger (Sarpanch/Admin Panel)
function initWaterShortageCalculator(formId, resultDivId) {
    const form = document.getElementById(formId);
    const resDiv = document.getElementById(resultDivId);

    if (!form || !resDiv) return;

    form.addEventListener('submit', function(e) {
        e.preventDefault();
        
        const payload = {
            ward_id: form.querySelector('#ward_id').value,
            tank_capacity: parseFloat(form.querySelector('#tank_capacity').value),
            current_level: parseFloat(form.querySelector('#current_level').value),
            supply_duration: parseFloat(form.querySelector('#supply_duration').value),
            population: parseInt(form.querySelector('#population').value),
            temperature: parseFloat(form.querySelector('#temperature').value),
            water_quality: parseInt(form.querySelector('#water_quality').value)
        };

        fetch('/api/water_shortage_risk', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        })
        .then(res => res.json())
        .then(res => {
            if (res.success) {
                resDiv.innerHTML = `
                    <div class="alert ${res.alert_class} fade-in mt-3">
                        <h6 class="mb-1 font-weight-bold">${res.risk_label}</h6>
                        <p class="mb-0 text-sm">
                            ${res.risk_code === 1 
                                ? 'Warning: Reservoir levels and weather forecasts indicate a high likelihood of water shortfalls in this ward.' 
                                : 'System metrics indicate stable capacity to meet baseline consumption levels.'
                            }
                        </p>
                    </div>
                `;
            }
        });
    });
}
