document.addEventListener('DOMContentLoaded', async () => {

    // =========================================================================
    // UI Polish & Utilities Execution Core
    // =========================================================================
    const initUtils = () => {
        // Inject Dynamic Polish Utilities Styles logically
        const style = document.createElement('style');
        style.innerHTML = `
            /* Fullscreen Loader */
            #df-global-loader {
                position: fixed; top: 0; left: 0; width: 100vw; height: 100vh;
                background: rgba(13,13,13,0.7); backdrop-filter: blur(5px);
                z-index: 9999; display: flex; justify-content: center; align-items: center;
                opacity: 0; visibility: hidden; transition: 0.3s ease;
            }
            #df-global-loader.active { opacity: 1; visibility: visible; }
            .df-spinner-ring {
                width: 60px; height: 60px; border: 4px solid rgba(0, 212, 255, 0.1);
                border-top: 4px solid var(--accent-primary); border-radius: 50%;
                animation: dfSpin 1s linear infinite; box-shadow: 0 0 20px rgba(0,212,255,0.2);
            }
            @keyframes dfSpin { 100% { transform: rotate(360deg); } }
            
            /* Toast Notification Bounds */
            #df-toast-container { position: fixed; bottom: 30px; left: 30px; z-index: 10000; display: flex; flex-direction: column; gap: 10px; }
            .df-toast {
                min-width: 250px; background: var(--glass-bg); border-left: 4px solid var(--accent-primary);
                backdrop-filter: var(--glass-blur); border-radius: 8px; padding: 16px;
                color: #fff; font-family: var(--font-body); font-size: 14px;
                box-shadow: 0 10px 30px rgba(0,0,0,0.5);
                transform: translateX(-120%); transition: transform 0.4s cubic-bezier(0.16, 1, 0.3, 1), opacity 0.4s;
            }
            .df-toast.show { transform: translateX(0); }
            .df-toast.error { border-left-color: #FF4A4A; }
            .df-toast.success { border-left-color: #00E676; }
            
            /* Back to Top Component */
            #df-back-top {
                position: fixed; bottom: 30px; right: 30px; width: 50px; height: 50px;
                border-radius: 50%; background: var(--accent-primary); color: #000;
                display: flex; justify-content: center; align-items: center; font-size: 24px;
                border: none; cursor: pointer; box-shadow: 0 5px 20px rgba(0,212,255,0.4);
                transform: translateY(100px) scale(0.5); opacity: 0; transition: transform 0.4s cubic-bezier(0.16, 1, 0.3, 1), opacity 0.4s;
                z-index: 9900;
            }
            #df-back-top.visible { transform: translateY(0) scale(1); opacity: 1; }
            #df-back-top:hover { transform: translateY(-5px) scale(1.05); }
        `;
        document.head.appendChild(style);

        // Core Nodes DOM Embed
        const loader = document.createElement('div');
        loader.id = 'df-global-loader';
        loader.innerHTML = `<div class="df-spinner-ring"></div>`;
        document.body.appendChild(loader);

        const toastCont = document.createElement('div');
        toastCont.id = 'df-toast-container';
        document.body.appendChild(toastCont);

        const btnTop = document.createElement('button');
        btnTop.id = 'df-back-top';
        btnTop.innerHTML = '↑';
        btnTop.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));
        document.body.appendChild(btnTop);
        
        // Window scroll listener for bounds organic activation
        window.addEventListener('scroll', () => {
            if(window.scrollY > 400) btnTop.classList.add('visible');
            else btnTop.classList.remove('visible');
        });
    };
    initUtils();

    // Map logic globally securely bounds mapping explicit commands natively
    window.showLoader = () => document.getElementById('df-global-loader').classList.add('active');
    window.hideLoader = () => document.getElementById('df-global-loader').classList.remove('active');
    
    // Toast execution organically mapped internally securely
    window.showToast = (msg, type = 'info') => {
        const t = document.createElement('div');
        t.className = `df-toast ${type}`;
        t.innerText = msg;
        document.getElementById('df-toast-container').appendChild(t);
        // Force UI reflow
        t.offsetHeight; 
        t.classList.add('show');
        setTimeout(() => {
            t.classList.remove('show');
            setTimeout(() => t.remove(), 400);
        }, 3000);
    };

    // Override universal fetch architecture to wrap visual representations organically dynamically
    const originalFetch = window.fetch;
    window.fetch = async function(...args) {
        window.showLoader();
        try {
            const res = await originalFetch.apply(this, args);
            window.hideLoader();
            return res;
        } catch(err) {
            window.hideLoader();
            throw err;
        }
    };


    // =========================================================================
    // Sidebar Architecture Configuration Base
    // =========================================================================
    const hamburgerBtn = document.getElementById('hamburger-toggle');
    const closeSidebarBtn = document.getElementById('close-sidebar');
    const sidebar = document.getElementById('sidebar');
    const sidebarOverlay = document.getElementById('sidebar-overlay');

    function openSidebar() {
        sidebar.classList.add('active');
        sidebarOverlay.classList.add('active');
        document.body.style.overflow = 'hidden'; 
        if(closeSidebarBtn) closeSidebarBtn.focus(); 
    }

    function closeSidebar() {
        sidebar.classList.remove('active');
        sidebarOverlay.classList.remove('active');
        document.body.style.overflow = '';
        if(hamburgerBtn) hamburgerBtn.focus(); 
    }

    if (hamburgerBtn) hamburgerBtn.addEventListener('click', openSidebar);
    if (closeSidebarBtn) closeSidebarBtn.addEventListener('click', closeSidebar);
    if (sidebarOverlay) sidebarOverlay.addEventListener('click', closeSidebar);
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && sidebar.classList.contains('active')) closeSidebar();
    });


    // =========================================================================
    // Automated Active Session Profiling & Security Validation
    // =========================================================================
    const token = localStorage.getItem('df_token');
    if (token) {
        try {
            // Execution explicitly fetches logic verifying token validity internally natively bypass global fetch wrapping explicitly
            const res = await originalFetch.call(window, `${CONFIG.BASE_URL}/api/auth/me`, {
                headers: { 'Authorization': `Bearer ${token}` }
            });
            const d = await res.json();
            
            if (d.success) {
                const user = d.data.user;
                const initials = user.name.substring(0,2).toUpperCase();
                
                const profileNav = document.querySelector('.profile-icon');
                if (profileNav) {
                    profileNav.innerHTML = `<div style="width:34px; height:34px; border-radius:50%; background:var(--accent-primary); color:#000; display:flex; align-items:center; justify-content:center; font-weight:bold; font-size:15px; font-family:var(--font-heading); box-shadow: 0 0 10px rgba(0,212,255,0.4);">${initials}</div>`;
                    profileNav.style.position = 'relative';
                    profileNav.href = "javascript:void(0)";
                    
                    const dropdown = document.createElement('div');
                    dropdown.style.cssText = "position:absolute; top:45px; right:0; background:var(--card-bg); border:1px solid rgba(0,212,255,0.3); padding:10px; border-radius:8px; display:none; flex-direction:column; gap:10px; min-width:140px; box-shadow:0 10px 20px rgba(0,0,0,0.5); z-index:1000;";
                    dropdown.innerHTML = `
                        <div style="font-size:12px; color:rgba(255,255,255,0.6); margin-bottom:4px; text-align:center;">${user.name}</div>
                        <button id="btn-logout" class="btn-secondary" style="width:100%; font-size:13px; padding:8px;">Logout</button>
                    `;
                    
                    const navRight = profileNav.parentElement;
                    navRight.style.position = 'relative';
                    navRight.appendChild(dropdown);
                    
                    profileNav.addEventListener('click', (e) => {
                        e.stopPropagation();
                        dropdown.style.display = dropdown.style.display === 'flex' ? 'none' : 'flex';
                    });
                    
                    document.addEventListener('click', () => dropdown.style.display = 'none');
                    document.getElementById('btn-logout').addEventListener('click', () => {
                        localStorage.removeItem('df_token');
                        window.showToast("Logged out securely bounds.", "info");
                        setTimeout(() => window.location.href = '/login', 400);
                    });
                }
            } else {
                localStorage.removeItem('df_token');
            }
        } catch(e) {}
    }
});
