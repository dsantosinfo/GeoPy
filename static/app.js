const { createApp } = Vue;

const app = createApp({
    data() {
        return {
            map: null,
            userMarker: null,
            empresaMarkers: [],
            loading: false,
            error: null,
            empresas: [],
            categorias: [],
            filtroCategoria: '',
            userLocation: null,
            mapReady: false,
            routeControl: null,
            routeInfo: null
        }
    },
    async mounted() {
        try {
            this.initMap();
            await this.loadCategorias();
            await this.loadEmpresas();
        } catch (error) {
            console.error('Erro na inicialização:', error);
            this.error = 'Erro ao carregar dados';
        }
    },
    methods: {
        initMap() {
            try {
                this.map = L.map("map").setView([-23.5505, -46.6333], 10);
                L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
                    attribution: "© OpenStreetMap contributors"
                }).addTo(this.map);
                this.mapReady = true;
            } catch (error) {
                console.error('Erro ao inicializar mapa:', error);
            }
        },

        async loadCategorias() {
            try {
                const response = await fetch('/categorias');
                if (response.ok) {
                    this.categorias = await response.json();
                }
            } catch (error) {
                console.error('Erro ao carregar categorias:', error);
            }
        },

        async loadEmpresas() {
            try {
                let url = '/empresas';
                const params = new URLSearchParams();
                
                if (this.userLocation) {
                    params.append('lat', this.userLocation.lat);
                    params.append('lng', this.userLocation.lng);
                }
                
                if (this.filtroCategoria) {
                    params.append('categoria', this.filtroCategoria);
                }
                
                if (params.toString()) {
                    url += '?' + params.toString();
                }
                
                const response = await fetch(url);
                if (response.ok) {
                    this.empresas = await response.json();
                    if (this.mapReady) {
                        this.updateMapMarkers();
                    }
                }
            } catch (error) {
                console.error('Erro ao carregar empresas:', error);
            }
        },

        updateMapMarkers() {
            if (!this.map) return;
            
            // Limpar marcadores existentes
            this.empresaMarkers.forEach(marker => {
                try {
                    this.map.removeLayer(marker);
                } catch (e) {}
            });
            this.empresaMarkers = [];
            
            // Adicionar marcadores das empresas
            this.empresas.forEach(empresa => {
                try {
                    const marker = L.marker([empresa.latitude, empresa.longitude])
                        .addTo(this.map)
                        .bindPopup(`
                            <div class="p-2">
                                <b>${empresa.nome}</b><br>
                                ${empresa.categoria}<br>
                                ${empresa.endereco}<br>
                                📞 ${empresa.telefone}<br>
                                <button onclick="window.vueApp.showRoute({id: ${empresa.id}, nome: '${empresa.nome}', latitude: ${empresa.latitude}, longitude: ${empresa.longitude}})" 
                                        class="mt-2 bg-blue-500 text-white px-3 py-1 rounded text-sm hover:bg-blue-600">
                                    🗺️ Ver Rota
                                </button>
                            </div>
                        `);
                    this.empresaMarkers.push(marker);
                } catch (error) {
                    console.error('Erro ao adicionar marcador:', error);
                }
            });
        },

        focusEmpresa(empresa) {
            if (!this.map) return;
            
            try {
                this.map.setView([empresa.latitude, empresa.longitude], 16);
                const marker = this.empresaMarkers.find(m => 
                    Math.abs(m.getLatLng().lat - empresa.latitude) < 0.0001 && 
                    Math.abs(m.getLatLng().lng - empresa.longitude) < 0.0001
                );
                if (marker) marker.openPopup();
            } catch (error) {
                console.error('Erro ao focar empresa:', error);
            }
        },

        showRoute(empresa) {
            if (!this.userLocation) {
                alert('📍 Primeiro obtenha sua localização para calcular a rota!');
                return;
            }

            this.clearRoute();

            try {
                this.routeControl = L.Routing.control({
                    waypoints: [
                        L.latLng(this.userLocation.lat, this.userLocation.lng),
                        L.latLng(empresa.latitude, empresa.longitude)
                    ],
                    routeWhileDragging: false,
                    addWaypoints: false,
                    createMarker: function() { return null; }, // Não criar marcadores extras
                    lineOptions: {
                        styles: [{ color: '#3b82f6', weight: 4, opacity: 0.7 }]
                    }
                }).on('routesfound', (e) => {
                    const routes = e.routes;
                    const summary = routes[0].summary;
                    
                    this.routeInfo = {
                        distance: (summary.totalDistance / 1000).toFixed(1) + ' km',
                        time: Math.round(summary.totalTime / 60) + ' min'
                    };
                }).addTo(this.map);

                // Focar na empresa
                this.focusEmpresa(empresa);
            } catch (error) {
                console.error('Erro ao calcular rota:', error);
                alert('❌ Erro ao calcular rota');
            }
        },

        clearRoute() {
            if (this.routeControl) {
                this.map.removeControl(this.routeControl);
                this.routeControl = null;
                this.routeInfo = null;
            }
        },

        getLocation() {
            if (!navigator.geolocation) {
                this.error = "Geolocalização não suportada";
                return;
            }

            this.loading = true;
            this.error = null;
            
            navigator.geolocation.getCurrentPosition(
                (position) => {
                    this.userLocation = {
                        lat: position.coords.latitude,
                        lng: position.coords.longitude
                    };
                    
                    if (this.userMarker && this.map) {
                        this.map.removeLayer(this.userMarker);
                    }
                    
                    if (this.map) {
                        this.userMarker = L.marker([this.userLocation.lat, this.userLocation.lng])
                            .addTo(this.map)
                            .bindPopup("📍 Você está aqui")
                            .openPopup();
                        
                        this.map.setView([this.userLocation.lat, this.userLocation.lng], 13);
                    }
                    
                    this.loadEmpresas();
                    this.loading = false;
                },
                (error) => {
                    console.error('Erro de geolocalização:', error);
                    this.error = "Erro ao obter localização";
                    this.loading = false;
                }
            );
        }
    }
});

// Montar o app e criar referência global
const mountedApp = app.mount("#app");
window.vueApp = mountedApp;
