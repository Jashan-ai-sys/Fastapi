const API_URL = '/patients';

// DOM Elements
const grid = document.getElementById('patientsGrid');
const loading = document.getElementById('loadingIndicator');
const totalPatientsEl = document.getElementById('totalPatients');
const obeseCountEl = document.getElementById('obeseCount');

// Filter Elements
const filterCity = document.getElementById('filterCity');
const filterGender = document.getElementById('filterGender');
const filterVerdict = document.getElementById('filterVerdict');
const sortBy = document.getElementById('sortBy');
const sortOrderBtn = document.getElementById('sortOrderBtn');

// Modal Elements
const modal = document.getElementById('patientModal');
const form = document.getElementById('patientForm');
const addBtn = document.getElementById('addPatientBtn');
const closeBtn = document.getElementById('closeModalBtn');
const cancelBtn = document.getElementById('cancelModalBtn');
const modalTitle = document.getElementById('modalTitle');

// State
let isEditing = false;
let currentSortOrder = 'asc';

// Debounce helper for text input
let timeout = null;

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    fetchPatients();
    setupEventListeners();
});

function setupEventListeners() {
    // Filters
    filterCity.addEventListener('input', () => {
        clearTimeout(timeout);
        timeout = setTimeout(fetchPatients, 500);
    });
    filterGender.addEventListener('change', fetchPatients);
    filterVerdict.addEventListener('change', fetchPatients);
    sortBy.addEventListener('change', fetchPatients);
    
    sortOrderBtn.addEventListener('click', () => {
        currentSortOrder = currentSortOrder === 'asc' ? 'desc' : 'asc';
        sortOrderBtn.innerHTML = currentSortOrder === 'asc' 
            ? '<i class="fa-solid fa-arrow-up-short-wide"></i>'
            : '<i class="fa-solid fa-arrow-down-wide-short"></i>';
        fetchPatients();
    });

    // Modal
    addBtn.addEventListener('click', () => openModal());
    closeBtn.addEventListener('click', closeModal);
    cancelBtn.addEventListener('click', closeModal);
    
    form.addEventListener('submit', handleSave);
}

// Fetch and render
async function fetchPatients() {
    grid.innerHTML = '';
    loading.classList.remove('hidden');

    // Build query params
    const params = new URLSearchParams();
    if(filterCity.value) params.append('city', filterCity.value);
    if(filterGender.value) params.append('gender', filterGender.value);
    if(filterVerdict.value) params.append('verdict', filterVerdict.value);
    params.append('sort_by', sortBy.value);
    params.append('order', currentSortOrder);

    try {
        const res = await fetch(`${API_URL}/?${params.toString()}`);
        if (!res.ok) throw new Error('Failed to fetch');
        const data = await res.json();
        
        updateStats(data);
        renderPatients(data);
    } catch (err) {
        console.error(err);
        grid.innerHTML = `<div style="grid-column: 1/-1; text-align: center; color: var(--badge-danger);">Failed to load data. Ensure backend is running.</div>`;
    } finally {
        loading.classList.add('hidden');
    }
}

function updateStats(patients) {
    totalPatientsEl.textContent = patients.length;
    const obese = patients.filter(p => p.verdict === 'Obese').length;
    obeseCountEl.textContent = obese;
}

function renderPatients(patients) {
    if (patients.length === 0) {
        grid.innerHTML = `<div style="grid-column: 1/-1; text-align: center; color: var(--text-muted); margin-top: 2rem;">No patients found matching the criteria.</div>`;
        return;
    }

    patients.forEach(p => {
        const card = document.createElement('div');
        card.className = 'glass-panel patient-card';
        
        let badgeClass = 'badge-normal';
        if (p.verdict === 'Overweight' || p.verdict === 'Underweight') badgeClass = 'badge-warning';
        if (p.verdict === 'Obese') badgeClass = 'badge-danger';

        card.innerHTML = `
            <div class="card-header">
                <div>
                    <h3 class="patient-name">${p.name}</h3>
                    <span class="patient-id">${p.id}</span>
                </div>
                <div class="card-actions">
                    <button class="btn-edit-text" onclick="editPatient('${p.id}')"><i class="fa-regular fa-pen-to-square"></i></button>
                    <button class="btn-danger-text" onclick="deletePatient('${p.id}')"><i class="fa-regular fa-trash-can"></i></button>
                </div>
            </div>
            
            <div class="patient-details">
                <div class="detail-item">
                    <i class="fa-solid fa-user"></i> <span class="detail-value">${p.age} yrs, ${p.gender}</span>
                </div>
                <div class="detail-item">
                    <i class="fa-solid fa-location-dot"></i> <span class="detail-value">${p.city}</span>
                </div>
                <div class="detail-item">
                    <i class="fa-solid fa-ruler-vertical"></i> <span class="detail-value">${p.height} m</span>
                </div>
                <div class="detail-item">
                    <i class="fa-solid fa-weight-hanging"></i> <span class="detail-value">${p.weight} kg</span>
                </div>
            </div>

            <div class="bmi-section">
                <span>BMI: <span class="bmi-value">${p.bmi}</span></span>
                <span class="bmi-badge ${badgeClass}">${p.verdict}</span>
            </div>
        `;
        grid.appendChild(card);
    });
}

// Actions
async function deletePatient(id) {
    if (!confirm(`Are you sure you want to delete patient ${id}?`)) return;
    
    try {
        const res = await fetch(`${API_URL}/${id}`, { method: 'DELETE' });
        if (res.ok) fetchPatients();
        else alert('Failed to delete');
    } catch (err) {
        console.error(err);
    }
}

async function handleSave(e) {
    e.preventDefault();
    
    const id = document.getElementById('patientId').value;
    const payload = {
        name: document.getElementById('patientName').value,
        city: document.getElementById('patientCity').value,
        age: parseInt(document.getElementById('patientAge').value),
        gender: document.getElementById('patientGender').value,
        height: parseFloat(document.getElementById('patientHeight').value),
        weight: parseFloat(document.getElementById('patientWeight').value)
    };

    try {
        let res;
        if (isEditing) {
            res = await fetch(`${API_URL}/${id}`, {
                method: 'PATCH',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
        } else {
            payload.id = id;
            res = await fetch(`${API_URL}/`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
        }

        if (res.ok) {
            closeModal();
            fetchPatients();
        } else {
            const error = await res.json();
            alert(`Error: ${JSON.stringify(error.detail)}`);
        }
    } catch (err) {
        console.error(err);
    }
}

// Modal management
async function editPatient(id) {
    isEditing = true;
    modalTitle.innerHTML = `<i class="fa-solid fa-user-pen"></i> Edit Patient`;
    document.getElementById('patientId').disabled = true;
    
    try {
        const res = await fetch(`${API_URL}/${id}`);
        const p = await res.json();
        
        document.getElementById('patientId').value = p.id;
        document.getElementById('patientName').value = p.name;
        document.getElementById('patientCity').value = p.city;
        document.getElementById('patientAge').value = p.age;
        document.getElementById('patientGender').value = p.gender;
        document.getElementById('patientHeight').value = p.height;
        document.getElementById('patientWeight').value = p.weight;
        
        modal.classList.add('active');
    } catch (err) {
        console.error(err);
    }
}

function openModal() {
    isEditing = false;
    modalTitle.innerHTML = `<i class="fa-solid fa-user-plus"></i> Add Patient`;
    form.reset();
    document.getElementById('patientId').disabled = false;
    modal.classList.add('active');
}

function closeModal() {
    modal.classList.remove('active');
}
