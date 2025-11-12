const container = document.getElementById('container');
const langSwitch = document.getElementById('langSwitch');

let isSignup = false;
let isArabic = true;

const texts = {
    ar: {
        loginTitle: "تسجيل الدخول",
        signupTitle: "إنشاء حساب",
        loginUsernameLabel: "البريد الإلكتروني",
        loginPasswordLabel: "كلمة المرور",
        loginSubmit: "تسجيل الدخول",
        signupUsernameLabel: "اسم المستخدم",
        signupEmailLabel: "البريد الإلكتروني",
        signupPasswordLabel: "كلمة المرور",
        signupSubmit: "إنشاء حساب",
        switchToLoginInfo: "تسجيل الدخول",
        langButton: "عربي",
        welcome: "مرحبًا بك",
        subtitle: "سجل الدخول لاستكشاف عالم Velora",
        remember: "تذكرني",
        forgotPassword: "نسيت كلمة المرور؟",
        noAccount: "ليس لديك حساب؟",
        register: "سجل الآن"
    },
    en: {
        loginTitle: "Login",
        signupTitle: "Sign Up",
        loginUsernameLabel: "Email",
        loginPasswordLabel: "Password",
        loginSubmit: "Log In",
        signupUsernameLabel: "Username",
        signupEmailLabel: "Email",
        signupPasswordLabel: "Password",
        signupSubmit: "Sign Up",
        switchToLoginInfo: "Login",
        langButton: "EN",
        welcome: "Welcome Back",
        subtitle: "Sign in to explore Velora world",
        remember: "Remember Me",
        forgotPassword: "Forgot Password?",
        noAccount: "Don't have an account?",
        register: "Register Now"
    }
};

function renderUI() {
    const lang = isArabic ? 'ar' : 'en';
    const t = texts[lang];

    // تعيين اتجاه الصفحة
    document.documentElement.lang = lang;
    document.documentElement.dir = isArabic ? 'rtl' : 'ltr';

    // تحديث زر اللغة
    langSwitch.textContent = t.langButton;

    // تحديث محتوى البطاقة
    if (isSignup) {
        container.innerHTML = `
            <div class="card-header">
                <h1>${t.signupTitle}</h1>
                <p>${t.subtitle}</p>
            </div>
            <form>
                <div class="input-group">
                    <label>${t.signupUsernameLabel}</label>
                    <input type="text" autocomplete="username" required />
                </div>
                <div class="input-group">
                    <label>${t.signupEmailLabel}</label>
                    <input type="email" autocomplete="email" required />
                </div>
                <div class="input-group">
                    <label>${t.signupPasswordLabel}</label>
                    <input type="password" autocomplete="new-password" required />
                </div>
                <div class="remember-forgot">
                    <label class="remember">
                        <input type="checkbox" id="remember" />
                        <span>${t.remember}</span>
                    </label>
                </div>
                <button type="submit" class="login-btn">${t.signupSubmit}</button>
                <div class="switch-container">
                    <div class="switch-ball-container" id="switchForm">
                        <div class="switch-info" >${t.switchToLoginInfo}</div>
                        <div class="switch-ball signup" id="switchBall"></div>
                    </div>
                </div>
                <div class="register-link">
                    <p>${t.noAccount} <a href="#">${t.register}</a></p>
                </div>
            </form>
        `;
    } else {
        container.innerHTML = `
            <div class="card-header">
                <h1>${t.loginTitle}</h1>
                <p>${t.subtitle}</p>
            </div>
            <form>
                <div class="input-group">
                    <label>${t.loginUsernameLabel}</label>
                    <input type="text" autocomplete="username" required />
                </div>
                <div class="input-group">
                    <label>${t.loginPasswordLabel}</label>
                    <input type="password" autocomplete="current-password" required />
                </div>
                <div class="remember-forgot">
                    <label class="remember">
                        <input type="checkbox" id="remember" />
                        <span>${t.remember}</span>
                    </label>
                    <div class="forgot-password">
                        <a href="#">${t.forgotPassword}</a>
                    </div>
                </div>
                <button type="submit" class="login-btn"onclick="window.location.href='settings.html'" >${t.loginSubmit}</button>
                <div class="switch-container">
                    <div class="switch-ball-container" id="switchForm"> </div>
                        
                </div>
                <div class="register-link">
                    <p>${t.noAccount} <a href="#">${t.register}</a></p>
                </div>
            </form>
        `;
    }

    // إضافة مستمعي الأحداث
    const switchBall = document.getElementById('switchBall');
    if (switchBall) {
        switchBall.addEventListener('click', toggleForm);
    }

    const switchForm = document.getElementById('switchForm');
    if (switchForm) {
        switchForm.addEventListener('click', toggleForm);
    }
}

function toggleForm() {
    isSignup = !isSignup;
    renderUI();
}

function toggleLanguage() {
    isArabic = !isArabic;
    renderUI();
}
// إنشاء جسيمات خلفية فاخرة
function createParticles() {
    const particlesContainer = document.getElementById('particles');
    const particleCount = 30;

    for (let i = 0; i < particleCount; i++) {
        const particle = document.createElement('div');
        particle.classList.add('particle');

        // أحجام وأوضاع عشوائية
        const size = Math.random() * 10 + 2;
        const posX = Math.random() * 100;
        const posY = Math.random() * 100;
        const duration = Math.random() * 20 + 10;

        particle.style.width = `${size}px`;
        particle.style.height = `${size}px`;
        particle.style.left = `${posX}%`;
        particle.style.top = `${posY}%`;
        particle.style.animationDuration = `${duration}s`;

        particlesContainer.appendChild(particle);
    }
}

// تهيئة الجسيمات عند تحميل الصفحة
window.onload = createParticles;

// إضافة مستمع حدث لزر اللغة
langSwitch.addEventListener('click', toggleLanguage);

// تهيئة الواجهة
renderUI();