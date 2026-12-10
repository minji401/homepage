/* ==========================================================================
   1. 메인 갤러리: 한 장씩 끊김 없이 넘기기
   ========================================================================== */
(function () {
    const slider = document.getElementById("hmSlider");
    if (!slider) return;
    const view = slider.querySelector(".hm-slider-view");
    const track = slider.querySelector(".hm-slider-track");
    const prevBtn = slider.querySelector(".hm-slider-prev");
    const nextBtn = slider.querySelector(".hm-slider-next");
    const AUTO_MS = 5000;
    const MOVE_MS = 500;
    const calm = window.matchMedia("(prefers-reduced-motion: reduce)");
    let moving = false;
    let paused = false;

    function step() {
        const gap = parseFloat(window.getComputedStyle(track).columnGap) || 0;
        return track.firstElementChild.getBoundingClientRect().width + gap;
    }

    function canMove() {
        return track.scrollWidth > view.clientWidth + 1;
    }

    function place(x, animate) {
        track.style.transition = animate ? "transform " + MOVE_MS + "ms ease" : "none";
        track.style.transform = x ? "translateX(" + x + "px)" : "none";
    }

    function move(dir) {
        if (moving || !canMove()) return;
        const animate = !calm.matches;
        const width = step();
        moving = true;
        if (dir > 0) {
            place(-width, animate);
        } else {
            track.prepend(track.lastElementChild);
            place(-width, false);
            track.getBoundingClientRect();
            place(0, animate);
        }
        window.setTimeout(function () {
            if (dir > 0) track.append(track.firstElementChild);
            place(0, false);
            moving = false;
        }, animate ? MOVE_MS : 0);
    }

    function syncArrows() {
        const on = canMove();
        prevBtn.hidden = !on;
        nextBtn.hidden = !on;
    }

    prevBtn.addEventListener("click", function () { move(-1); });
    nextBtn.addEventListener("click", function () { move(1); });
    slider.addEventListener("mouseenter", function () { paused = true; });
    slider.addEventListener("mouseleave", function () { paused = false; });
    slider.addEventListener("focusin", function (e) {
        if (e.target.matches(":focus-visible")) paused = true;
    });
    slider.addEventListener("focusout", function () { paused = false; });

    let startX = null;
    let startY = 0;
    view.addEventListener("touchstart", function (e) {
        paused = true;
        startX = e.touches[0].clientX;
        startY = e.touches[0].clientY;
    }, { passive: true });
    view.addEventListener("touchend", function (e) {
        paused = false;
        if (startX === null) return;
        const dx = e.changedTouches[0].clientX - startX;
        const dy = e.changedTouches[0].clientY - startY;
        startX = null;
        if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy)) move(dx < 0 ? 1 : -1);
    });
    view.addEventListener("touchcancel", function () { paused = false; startX = null; });

    syncArrows();
    window.addEventListener("resize", syncArrows);
    window.setInterval(function () {
        if (!paused && !document.hidden && !calm.matches) move(1);
    }, AUTO_MS);
})();


/* ==========================================================================
   2. 식단표 날짜 변경 로직
   ========================================================================== */
(function () {
    const dateDisplay = document.getElementById("current-date");
    const menuList = document.getElementById("menu-list");
    const prevBtn = document.getElementById("prev-day");
    const nextBtn = document.getElementById("next-day");
    if (!dateDisplay || !menuList) return;

    let days = [];
    const dataEl = document.getElementById("diet-data");
    if (dataEl) {
        try { days = JSON.parse(dataEl.textContent); } catch (err) { days = []; }
    }
    function emptyHint() {
        const hint = document.createElement("p");
        hint.className = "meal-empty";
        hint.textContent = "관리자가 식단을 등록하면 여기에 표시됩니다.";
        return hint;
    }

    function mealsFromDay(day) {
        if (day && Array.isArray(day.meals) && day.meals.length) return day.meals;
        const parsed = [];
        (day && day.items ? day.items : []).forEach(function (item) {
            if (item && typeof item === "object" && !Array.isArray(item) && item.label) {
                parsed.push({ label: item.label, text: item.text || "", tone: item.tone || "" });
                return;
            }
            if (Array.isArray(item) && item.length >= 2) {
                parsed.push({ label: item[0], text: item[1] });
                return;
            }
            const value = String(item || "");
            const match = value.match(/^(아침|점심|저녁|간식)\s+(.+)$/);
            if (match) parsed.push({ label: match[1], text: match[2] });
            else parsed.push({ label: "", text: value });
        });
        return parsed;
    }

    function badgeClass(meal) {
        if (meal.tone === "highlight" || meal.label === "점심") return "meal-badge badge-highlight";
        if (meal.tone === "snack" || meal.label === "간식") return "meal-badge badge-snack";
        return "meal-badge";
    }

    function renderMeals(meals) {
        menuList.innerHTML = "";
        if (!meals.length) {
            menuList.appendChild(emptyHint());
            return;
        }
        meals.forEach(function (meal) {
            const row = document.createElement("div");
            row.className = "meal-row";
            if (meal.label) {
                const badge = document.createElement("span");
                badge.className = badgeClass(meal);
                badge.textContent = meal.label;
                row.appendChild(badge);
            }
            const items = document.createElement("p");
            items.className = "meal-items";
            items.textContent = meal.text || "준비 중";
            row.appendChild(items);
            menuList.appendChild(row);
        });
    }

    if (!Array.isArray(days) || !days.length) {
        dateDisplay.textContent = "식단 준비 중";
        renderMeals([]);
        if (prevBtn) prevBtn.disabled = true;
        if (nextBtn) nextBtn.disabled = true;
        return;
    }

    const now = new Date();
    const today = now.getFullYear() + "-" + String(now.getMonth() + 1).padStart(2, "0") + "-" + String(now.getDate()).padStart(2, "0");
    let index = days.findIndex(function (day) { return day.date === today; });
    if (index < 0) index = 0;

    function renderDiet() {
        const day = days[index];
        dateDisplay.textContent = day.label || day.date;
        renderMeals(mealsFromDay(day));
        if (prevBtn) prevBtn.disabled = index <= 0;
        if (nextBtn) nextBtn.disabled = index >= days.length - 1;
    }

    if (prevBtn) {
        prevBtn.addEventListener("click", function () {
            if (index > 0) { index -= 1; renderDiet(); }
        });
    }
    if (nextBtn) {
        nextBtn.addEventListener("click", function () {
            if (index < days.length - 1) { index += 1; renderDiet(); }
        });
    }
    renderDiet();
})();


/* ==========================================================================
   3. 메인 비주얼 슬라이더 제어 로직 (무한 루프 수정본)
   ========================================================================== */
const sliderWrapper = document.querySelector('.main-slider .slider-wrapper');
const sliderItems = document.querySelectorAll('.main-slider .slider-item');
const slideTotalIndex = sliderItems.length; // 원본 개수 (3)
if (sliderWrapper && sliderItems.length) {

const btnPrev = document.getElementById('slider-prev');
const btnNext = document.getElementById('slider-next');
const btnToggle = document.getElementById('slider-toggle');
const txtCurrent = document.getElementById('slide-current');
const txtTotal = document.getElementById('slide-total');

// 무한 루프를 위해 첫 번째 슬라이드를 복사하여 맨 뒤에 추가
const firstClone = sliderItems[0].cloneNode(true);
sliderWrapper.appendChild(firstClone);

let slideIndex = 0;
let sliderTimer = null;
let isPlaying = true;
let isTransitioning = false; // 연속 클릭 방지 플래그

if (txtTotal) txtTotal.textContent = slideTotalIndex;

function moveMainSlide(pos) {
    if (isTransitioning) return;
    isTransitioning = true;

    slideIndex = pos;
    sliderWrapper.style.transition = 'transform 0.5s ease-in-out';
    sliderWrapper.style.transform = `translateX(-${slideIndex * 100}%)`;

    // 텍스트 카운터 업데이트
    if (slideIndex >= slideTotalIndex) {
        txtCurrent.textContent = 1;
    } else if (slideIndex < 0) {
        txtCurrent.textContent = slideTotalIndex;
    } else {
        txtCurrent.textContent = slideIndex + 1;
    }
}

// 애니메이션이 완전히 끝난 후 순간이동 처리 (Transition End 이벤트 활용)
sliderWrapper.addEventListener('transitionend', () => {
    isTransitioning = false;

    // 마지막 복사본(4번째)에 도달했을 때 -> 진짜 1번째로 순간이동
    if (slideIndex >= slideTotalIndex) {
        sliderWrapper.style.transition = 'none';
        slideIndex = 0;
        sliderWrapper.style.transform = `translateX(0%)`;
    }
    // 1번째 이전(왼쪽 복사본 생략형 처리)으로 갈 때 -> 진짜 마지막으로 순간이동
    if (slideIndex < 0) {
        sliderWrapper.style.transition = 'none';
        slideIndex = slideTotalIndex - 1;
        sliderWrapper.style.transform = `translateX(-${slideIndex * 100}%)`;
    }
});

// 자동 롤링 제어
function startSliderTimer() {
    if (!sliderTimer) {
        sliderTimer = setInterval(() => { moveMainSlide(slideIndex + 1); }, 3000);
    }
}

function stopSliderTimer() {
    clearInterval(sliderTimer);
    sliderTimer = null;
}

// 버튼 이벤트
btnNext.addEventListener('click', () => {
    if (isPlaying) stopSliderTimer();
    moveMainSlide(slideIndex + 1);
    if (isPlaying) startSliderTimer();
});

btnPrev.addEventListener('click', () => {
    if (isPlaying) stopSliderTimer();
    moveMainSlide(slideIndex - 1);
    if (isPlaying) startSliderTimer();
});

btnToggle.addEventListener('click', () => {
    if (isPlaying) {
        stopSliderTimer();
        btnToggle.innerHTML = '<i class="fas fa-play"></i>';
        isPlaying = false;
    } else {
        startSliderTimer();
        btnToggle.innerHTML = '<i class="fas fa-pause"></i>';
        isPlaying = true;
    }
});

// 최초 실행
startSliderTimer();
}