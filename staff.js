(function () {
    const toast = document.getElementById("staffToast");

    function showToast(text, isError) {
        if (!toast || !text) return;
        toast.hidden = false;
        toast.textContent = text;
        toast.classList.toggle("is-error", !!isError);
        clearTimeout(showToast.timer);
        showToast.timer = setTimeout(function () {
            toast.hidden = true;
        }, 2800);
    }

    document.querySelectorAll(".staff-flash li").forEach(function (item) {
        showToast(item.textContent, item.classList.contains("error"));
    });

    const checkAll = document.getElementById("checkAll");
    const bulkBar = document.getElementById("bulkBar");
    function syncBulk() {
        if (!bulkBar) return;
        const n = document.querySelectorAll('input[name="ids"]:checked').length;
        bulkBar.classList.toggle("is-active", n > 0);
        const label = document.getElementById("bulkCount");
        if (label) label.textContent = n ? n + "개 선택됨" : "글을 체크하면 여러 개를 한 번에 바꿀 수 있습니다.";
    }
    if (checkAll) {
        checkAll.addEventListener("change", function () {
            document.querySelectorAll('input[name="ids"]').forEach(function (box) {
                box.checked = checkAll.checked;
            });
            syncBulk();
        });
    }
    document.querySelectorAll('input[name="ids"]').forEach(function (box) {
        box.addEventListener("change", syncBulk);
    });
    syncBulk();

    const bulkForm = document.getElementById("bulkForm");
    if (bulkForm) {
        bulkForm.addEventListener("submit", function (e) {
            const action = (e.submitter && e.submitter.name === "bulk") ? e.submitter.value
                : (bulkForm.querySelector('select[name="bulk"]') || {}).value;
            const checked = bulkForm.querySelectorAll('input[name="ids"]:checked').length;
            if (!checked) {
                e.preventDefault();
                showToast("항목을 선택해 주세요.", true);
                return;
            }
            if (action === "delete" && !window.confirm("선택한 항목을 삭제할까요?")) {
                e.preventDefault();
            }
        });
    }

    document.querySelectorAll("[data-confirm]").forEach(function (btn) {
        btn.addEventListener("click", function (e) {
            if (!window.confirm(btn.getAttribute("data-confirm"))) {
                e.preventDefault();
            }
        });
    });

    function csrfToken() {
        const input = document.querySelector("[name=csrfmiddlewaretoken]");
        if (input && input.value) return input.value;
        const cookies = document.cookie ? document.cookie.split(";") : [];
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.indexOf("csrftoken=") === 0) {
                return decodeURIComponent(cookie.slice("csrftoken=".length));
            }
        }
        return "";
    }

    document.addEventListener("click", function (e) {
        const btn = e.target.closest(".js-staff-cancel");
        if (!btn) return;
        e.preventDefault();
        const id = btn.getAttribute("data-id");
        if (!id) return;
        const reason = window.prompt("취소 사유를 입력해 주세요:", "관리자 직권 취소");
        if (reason === null) return;
        const form = document.createElement("form");
        form.method = "post";
        form.action = "/staff/applications/" + id + "/";
        const fields = {
            csrfmiddlewaretoken: csrfToken(),
            status: "CANCELLED",
            cancel_reason: reason || "관리자 직권 취소",
            next: window.location.pathname + window.location.search
        };
        Object.keys(fields).forEach(function (key) {
            const input = document.createElement("input");
            input.type = "hidden";
            input.name = key;
            input.value = fields[key];
            form.appendChild(input);
        });
        document.body.appendChild(form);
        form.submit();
    });

    document.querySelectorAll(".js-image-input").forEach(function (input) {
        input.addEventListener("change", function () {
            const file = input.files && input.files[0];
            const preview = document.querySelector(input.getAttribute("data-preview"));
            if (!file || !preview) return;
            const reader = new FileReader();
            reader.onload = function () {
                preview.src = reader.result;
                preview.hidden = false;
            };
            reader.readAsDataURL(file);
        });
    });

    // 고른 사진 미리 보기와 빼기
    document.querySelectorAll(".js-photo-pick").forEach(function (input) {
        const list = document.querySelector(input.getAttribute("data-list"));
        if (!list) return;
        let picked = [];

        function sync() {
            const data = new DataTransfer();
            picked.forEach(function (file) { data.items.add(file); });
            input.files = data.files;
        }

        function draw() {
            list.querySelectorAll("img").forEach(function (img) { URL.revokeObjectURL(img.src); });
            list.textContent = "";
            picked.forEach(function (file, index) {
                const box = document.createElement("div");
                box.className = "photo-item";
                const img = document.createElement("img");
                img.src = URL.createObjectURL(file);
                img.alt = "고른 사진 " + (index + 1);
                box.appendChild(img);
                if (index === 0 && input.multiple) {
                    const tag = document.createElement("b");
                    tag.textContent = "대표";
                    box.appendChild(tag);
                }
                const remove = document.createElement("button");
                remove.type = "button";
                remove.textContent = "×";
                remove.setAttribute("aria-label", "이 사진 빼기");
                remove.addEventListener("click", function () {
                    picked.splice(index, 1);
                    sync();
                    draw();
                });
                box.appendChild(remove);
                list.appendChild(box);
            });
        }

        input.addEventListener("change", function () {
            const added = Array.from(input.files || []);
            if (!added.length && picked.length) {
                sync();
                return;
            }
            picked = input.multiple ? picked.concat(added) : added.slice(0, 1);
            sync();
            draw();
        });
    });

    // ---------- 글쓰기 서식 도구 (굵게·크기·색·정렬·목록) ----------
    // 편집 중에는 브라우저 기본 서식(font 태그)을 쓰고, 저장할 때만 rt-* 클래스로 바꾼다.
    // 서버(cms/richtext.py)가 한 번 더 걸러 허용된 태그·클래스만 남긴다.
    const RT_SIZES = { "2": "s", "5": "l", "6": "xl" };
    const RT_SIZE_BACK = { s: "2", l: "5", xl: "6" };
    const RT_COLORS = [
        { name: "기본", hex: "#010101", cls: "" },
        { name: "갈색", hex: "#5a4632", cls: "brown" },
        { name: "금색", hex: "#7a5c2e", cls: "gold" },
        { name: "빨강", hex: "#b3261e", cls: "red" },
        { name: "파랑", hex: "#1f5fa8", cls: "blue" },
        { name: "회색", hex: "#6b6259", cls: "gray" }
    ];
    const RT_MARKUP = /<\s*\/?\s*(p|div|br|strong|b|em|i|u|s|span|ul|ol|li|blockquote)\b[^>]*>/i;

    function rtEscape(text) {
        const div = document.createElement("div");
        div.textContent = text;
        return div.innerHTML;
    }

    function rtUnwrap(el) {
        while (el.firstChild) el.parentNode.insertBefore(el.firstChild, el);
        el.remove();
    }

    function rtColorClass(value) {
        const v = String(value || "").trim().toLowerCase();
        const found = RT_COLORS.find(function (c) { return c.hex === v; });
        return found ? found.cls : "";
    }

    // 저장된 HTML(rt-* 클래스) → 편집기 안의 모양(font 태그, text-align)
    function rtToEditor(html) {
        const box = document.createElement("div");
        box.innerHTML = html;
        box.querySelectorAll("span").forEach(function (span) {
            let inner = null;
            let outer = null;
            span.classList.forEach(function (cls) {
                let m = cls.match(/^rt-size-(s|l|xl)$/);
                if (m) {
                    const font = document.createElement("font");
                    font.setAttribute("size", RT_SIZE_BACK[m[1]]);
                    if (!outer) outer = font; else inner.appendChild(font);
                    inner = font;
                }
                m = cls.match(/^rt-color-(\w+)$/);
                if (m) {
                    const color = RT_COLORS.find(function (c) { return c.cls === m[1]; });
                    if (!color) return;
                    const font = document.createElement("font");
                    font.setAttribute("color", color.hex);
                    if (!outer) outer = font; else inner.appendChild(font);
                    inner = font;
                }
            });
            if (!outer) return;
            while (span.firstChild) inner.appendChild(span.firstChild);
            span.replaceWith(outer);
        });
        box.querySelectorAll("[class]").forEach(function (el) {
            const m = el.className.match(/rt-align-(center|right)/);
            if (m) el.style.textAlign = m[1];
            el.removeAttribute("class");
        });
        return box.innerHTML;
    }

    // 편집기 안의 모양 → 저장할 HTML
    function rtFromEditor(area) {
        const box = area.cloneNode(true);
        box.querySelectorAll("font").forEach(function (font) {
            const classes = [];
            const size = RT_SIZES[font.getAttribute("size")];
            if (size) classes.push("rt-size-" + size);
            const color = rtColorClass(font.getAttribute("color"));
            if (color) classes.push("rt-color-" + color);
            if (!classes.length) {
                rtUnwrap(font);
                return;
            }
            const span = document.createElement("span");
            span.className = classes.join(" ");
            while (font.firstChild) span.appendChild(font.firstChild);
            font.replaceWith(span);
        });
        box.querySelectorAll("*").forEach(function (el) {
            const align = (el.style && el.style.textAlign) || el.getAttribute("align") || "";
            const keep = el.tagName === "SPAN" ? Array.from(el.classList).filter(function (c) { return /^rt-/.test(c); }) : [];
            Array.from(el.attributes).forEach(function (attr) { el.removeAttribute(attr.name); });
            if (keep.length) el.className = keep.join(" ");
            if (align === "center" || align === "right") el.classList.add("rt-align-" + align);
            if (el.tagName === "SPAN" && !el.className) rtUnwrap(el);
        });
        const text = box.textContent.replace(/\u00a0/g, " ").trim();
        if (!text && !box.querySelector("li")) return "";
        return box.innerHTML.trim();
    }

    function rtButton(icon, label, onClick) {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "rt-btn";
        btn.title = label;
        btn.setAttribute("aria-label", label);
        btn.innerHTML = '<i class="fa-solid ' + icon + '" aria-hidden="true"></i>';
        btn.addEventListener("mousedown", function (e) { e.preventDefault(); });
        btn.addEventListener("click", onClick);
        return btn;
    }

    function rtSelect(label, options, onPick) {
        const select = document.createElement("select");
        select.className = "rt-select";
        select.title = label;
        select.setAttribute("aria-label", label);
        options.forEach(function (opt) {
            const o = document.createElement("option");
            o.value = opt[0];
            o.textContent = opt[1];
            select.appendChild(o);
        });
        select.addEventListener("change", function () { onPick(select.value); });
        return select;
    }

    document.querySelectorAll("textarea.js-rich").forEach(function (textarea) {
        const wrap = document.createElement("div");
        wrap.className = "rt-editor";
        const bar = document.createElement("div");
        bar.className = "rt-toolbar";
        bar.setAttribute("role", "toolbar");
        bar.setAttribute("aria-label", "글자 꾸미기");
        const area = document.createElement("div");
        area.className = "rt-area";
        area.contentEditable = "true";
        area.setAttribute("role", "textbox");
        area.setAttribute("aria-multiline", "true");
        area.setAttribute("aria-label", textarea.getAttribute("aria-label") || "내용");
        area.style.minHeight = Math.max(4, Number(textarea.getAttribute("rows")) || 8) * 1.8 + "em";
        const required = textarea.required;
        textarea.required = false;

        const raw = textarea.value || "";
        area.innerHTML = RT_MARKUP.test(raw) ? rtToEditor(raw) : rtEscape(raw).replace(/\r?\n/g, "<br>");

        let savedRange = null;
        function keepRange() {
            const sel = window.getSelection();
            if (sel.rangeCount && area.contains(sel.anchorNode)) savedRange = sel.getRangeAt(0).cloneRange();
        }
        function run(cmd, value) {
            area.focus();
            if (savedRange) {
                const sel = window.getSelection();
                sel.removeAllRanges();
                sel.addRange(savedRange);
            }
            document.execCommand("styleWithCSS", false, false);
            document.execCommand(cmd, false, value);
            keepRange();
            sync();
            refresh();
        }
        function sync() {
            textarea.value = rtFromEditor(area);
        }

        const boldBtn = rtButton("fa-bold", "굵게", function () { run("bold"); });
        const italicBtn = rtButton("fa-italic", "기울이기", function () { run("italic"); });
        const underBtn = rtButton("fa-underline", "밑줄", function () { run("underline"); });
        const sizeSel = rtSelect("글자 크기", [["3", "크기: 보통"], ["2", "작게"], ["5", "크게"], ["6", "아주 크게"]], function (v) { run("fontSize", v); });
        const colorSel = rtSelect("글자 색", RT_COLORS.map(function (c) { return [c.hex, "색: " + c.name]; }), function (v) { run("foreColor", v); });
        colorSel.options[0].textContent = "색: 기본";
        Array.from(colorSel.options).forEach(function (o, i) { if (i) o.textContent = RT_COLORS[i].name; o.style.color = i ? RT_COLORS[i].hex : ""; });

        function group(nodes) {
            const g = document.createElement("span");
            g.className = "rt-group";
            nodes.forEach(function (n) { g.appendChild(n); });
            bar.appendChild(g);
        }
        group([boldBtn, italicBtn, underBtn]);
        group([sizeSel, colorSel]);
        group([
            rtButton("fa-align-left", "왼쪽 맞춤", function () { run("justifyLeft"); }),
            rtButton("fa-align-center", "가운데 맞춤", function () { run("justifyCenter"); }),
            rtButton("fa-align-right", "오른쪽 맞춤", function () { run("justifyRight"); })
        ]);
        group([
            rtButton("fa-list-ul", "점 목록", function () { run("insertUnorderedList"); }),
            rtButton("fa-list-ol", "번호 목록", function () { run("insertOrderedList"); }),
            rtButton("fa-quote-left", "인용", function () { run("formatBlock", "blockquote"); })
        ]);
        group([rtButton("fa-eraser", "서식 지우기", function () { run("removeFormat"); run("formatBlock", "p"); })]);

        function refresh() {
            [[boldBtn, "bold"], [italicBtn, "italic"], [underBtn, "underline"]].forEach(function (pair) {
                let on = false;
                try { on = document.queryCommandState(pair[1]); } catch (_e) {}
                pair[0].classList.toggle("is-on", on);
                pair[0].setAttribute("aria-pressed", on ? "true" : "false");
            });
            let size = "";
            try { size = String(document.queryCommandValue("fontSize") || ""); } catch (_e) {}
            sizeSel.value = RT_SIZES[size] ? size : "3";
        }

        area.addEventListener("input", sync);
        area.addEventListener("keyup", function () { keepRange(); refresh(); });
        area.addEventListener("mouseup", function () { keepRange(); refresh(); });
        area.addEventListener("blur", keepRange);
        area.addEventListener("paste", function (e) {
            // 다른 곳의 서식은 가져오지 않고 글자만 붙인다.
            e.preventDefault();
            const text = (e.clipboardData || window.clipboardData).getData("text/plain");
            document.execCommand("insertText", false, text);
        });
        area.addEventListener("focus", function () {
            try { document.execCommand("defaultParagraphSeparator", false, "p"); } catch (_e) {}
        });

        wrap.appendChild(bar);
        wrap.appendChild(area);
        textarea.hidden = true;
        textarea.parentNode.insertBefore(wrap, textarea);
        sync();

        const form = textarea.form;
        if (form) {
            form.addEventListener("submit", function (e) {
                sync();
                if (required && !textarea.value) {
                    e.preventDefault();
                    e.stopImmediatePropagation();
                    showToast("내용을 입력해 주세요.", true);
                    area.focus();
                }
            });
        }
    });

    // ---------- 메인 첫 화면 윗줄·소개 문장 미리보기 ----------
    document.querySelectorAll(".js-hero-part").forEach(function (input) {
        const previews = document.querySelectorAll(input.getAttribute("data-preview"));
        const fallback = input.getAttribute("data-fallback") || "";
        function draw() {
            const text = input.value.replace(/\s+/g, " ").trim() || fallback;
            previews.forEach(function (el) { el.textContent = text; });
        }
        input.addEventListener("input", draw);
        draw();
    });

    // ---------- 메인 환영 문구 미리보기 ----------
    document.querySelectorAll("textarea.js-headline").forEach(function (textarea) {
        const previews = document.querySelectorAll(textarea.getAttribute("data-preview"));
        const fallback = textarea.getAttribute("data-fallback") || "";
        function draw() {
            const text = textarea.value.trim() || fallback;
            const lines = text.split(/\r?\n/).map(function (l) { return l.trim(); }).filter(Boolean);
            previews.forEach(function (h1) {
                h1.textContent = "";
                lines.forEach(function (line, i) {
                    if (i) h1.appendChild(document.createElement("br"));
                    h1.appendChild(document.createTextNode(line));
                });
            });
        }
        textarea.addEventListener("input", draw);
        draw();
    });

    const menuBtn = document.querySelector(".staff-menu-btn");
    if (menuBtn) {
        menuBtn.addEventListener("click", function () {
            const open = document.getElementById("staffSide").classList.toggle("is-open");
            menuBtn.setAttribute("aria-expanded", open ? "true" : "false");
        });
    }
})();
