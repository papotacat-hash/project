(function(){
  const form = document.getElementById('search-form');
  const queryInput = document.getElementById('search-query');
  const btn = document.getElementById('search-btn');
  const loader = document.getElementById('results-loader');
  const table = document.getElementById('results-table');
  const tbody = table.querySelector('tbody');
  const empty = document.getElementById('results-empty');

  function getAuthHeader(){
    const token = localStorage.getItem('api_token') || document.querySelector('meta[name="api-token"]') && document.querySelector('meta[name="api-token"]').content;
    return token ? { 'Authorization': 'Bearer ' + token } : {};
  }

  async function doSearch(q){
    if(!q || q.trim().length < 1) return;
    loader.style.display = '';
    table.style.display = 'none';
    empty.style.display = 'none';
    tbody.innerHTML = '';
    try{
      const headers = Object.assign({'Content-Type': 'application/json'}, getAuthHeader());
      const res = await fetch(`/api/expedientes/?q=${encodeURIComponent(q)}`, { headers });
      if(!res.ok) throw new Error('Error en la búsqueda');
      const data = await res.json();
      if(Array.isArray(data) && data.length){
        data.forEach(item => {
          const tr = document.createElement('tr');
          tr.innerHTML = `<td>${item.codigo}</td><td>${item.titulo}</td><td>${item.estado}</td><td>${item.responsable || ''}</td><td>${new Date(item.fecha_creacion).toLocaleString()}</td>`;
          tbody.appendChild(tr);
        });
        table.style.display = '';
      } else {
        empty.style.display = '';
      }
    }catch(err){
      console.error(err);
      empty.textContent = 'Error al realizar la búsqueda.';
      empty.style.display = '';
    }finally{
      loader.style.display = 'none';
    }
  }

  btn.addEventListener('click', ()=> doSearch(queryInput.value));
  queryInput.addEventListener('keydown', (e)=>{ if(e.key==='Enter'){ doSearch(queryInput.value); } });
})();
