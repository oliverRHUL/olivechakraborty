/* =========================================
   Shared navigation component
   ========================================= */

(function () {

    "use strict";

    // Locate the website root from this script.
    // Works on GitHub Pages and local servers.

    const scriptURL = document.currentScript.src;
    const siteRoot = new URL("../", scriptURL);

    const pageURL = (file) => {
        return new URL(file, siteRoot).href;
    };

    const currentPath = window.location.pathname;

    /* =====================================
       Navigation configuration

       Edit this section whenever you want
       to change your website menu.
       ===================================== */

    const navigation = [

        {
            label: "Research",
            children: [
                {
                    label: "Research Interests",
                    file: "research.html"
                },
                {
                    label: "Publications",
                    file: "publications.html"
                },
                {
                    label: "Research Projects",
                    file: "projects.html"
                }
            ]
        },

        {
            label: "Academic",
            children: [
                {
                    label: "Teaching",
                    file: "teaching.html"
                },
                {
                    label: "Student Supervision",
                    file: "supervision.html"
                }
            ]
        },

        {
            label: "Research Insights",
            file: "articles.html",
            section: "articles/"
        },

        {
            label: "About",
            children: [
                {
                    label: "Curriculum Vitae",
                    file: "cv.html"
                },
                {
                    label: "Beyond Cryptography",
                    file: "beyond.html"
                }
            ]
        },

        {
            label: "Contact",
            file: "contact.html"
        }

    ];

    /* Check whether a page is active */

    function isActive(item) {

        if (item.children) {
            return item.children.some(isActive);
        }

        const targetPath = new URL(
            item.file,
            siteRoot
        ).pathname;

        if (currentPath === targetPath) {
            return true;
        }

        if (item.section) {

            const sectionPath = new URL(
                item.section,
                siteRoot
            ).pathname;

            return currentPath.startsWith(sectionPath);
        }

        return false;
    }

    /* Create a navigation link */

    function createLink(item, className) {

        const link = document.createElement("a");

        link.href = pageURL(item.file);
        link.textContent = item.label;

        if (className) {
            link.className = className;
        }

        if (isActive(item)) {
            link.classList.add("is-active");
        }

        if (currentPath === new URL(link.href).pathname) {
            link.setAttribute("aria-current", "page");
        }

        return link;
    }

    /* Build the navigation */

    function initialiseNavigation() {

        const mount = document.getElementById(
            "shared-navigation"
        );

        if (!mount) {
            return;
        }

        mount.classList.add("site-navigation");

        mount.setAttribute(
            "aria-label",
            "Main navigation"
        );

        const mobileButton = document.createElement("button");

        mobileButton.className = "mobile-toggle";
        mobileButton.type = "button";

        mobileButton.setAttribute(
            "aria-label",
            "Toggle navigation"
        );

        mobileButton.setAttribute(
            "aria-expanded",
            "false"
        );

        mobileButton.setAttribute(
            "aria-controls",
            "shared-menu-list"
        );

        mobileButton.innerHTML =
            "<span></span><span></span><span></span>";

        const menu = document.createElement("ul");

        menu.className = "menu-list";
        menu.id = "shared-menu-list";

        const desktopQuery = window.matchMedia(
            "(min-width: 901px) and (hover: hover)"
        );

        /* Close dropdowns */

        function closeDropdowns(except = null) {

            menu.querySelectorAll(
                ".menu-item.is-open"
            ).forEach((item) => {

                if (item !== except) {

                    item.classList.remove("is-open");

                    const button = item.querySelector(
                        "button.menu-link"
                    );

                    if (button) {
                        button.setAttribute(
                            "aria-expanded",
                            "false"
                        );
                    }
                }
            });
        }

        /* Open a dropdown */

        function openDropdown(item, button) {

            closeDropdowns(item);

            item.classList.add("is-open");

            button.setAttribute(
                "aria-expanded",
                "true"
            );
        }

        /* Generate all menu items */

        navigation.forEach((item, index) => {

            const li = document.createElement("li");

            li.className = "menu-item";

            if (!item.children) {

                li.appendChild(
                    createLink(item, "menu-link")
                );

                menu.appendChild(li);

                return;
            }

            const button = document.createElement("button");

            button.type = "button";
            button.className = "menu-link";

            button.appendChild(
                document.createTextNode(item.label)
            );

            button.setAttribute(
                "aria-expanded",
                "false"
            );

            const panelID = "dropdown-panel-" + index;

            button.setAttribute(
                "aria-controls",
                panelID
            );

            if (isActive(item)) {
                button.classList.add("is-active");
            }

            const arrow = document.createElement("span");

            arrow.className = "dropdown-arrow";

            arrow.setAttribute("aria-hidden", "true");

            button.appendChild(arrow);

            const dropdown = document.createElement("ul");

            dropdown.className = "dropdown-panel";
            dropdown.id = panelID;

            item.children.forEach((child) => {

                const childLI = document.createElement("li");

                childLI.appendChild(
                    createLink(child)
                );

                dropdown.appendChild(childLI);
            });

            li.appendChild(button);
            li.appendChild(dropdown);

            /* Click support */

            button.addEventListener("click", () => {

                if (li.classList.contains("is-open")) {

                    closeDropdowns();

                } else {

                    openDropdown(li, button);
                }
            });

            /* Desktop hover support */

            li.addEventListener("mouseenter", () => {

                if (desktopQuery.matches) {
                    openDropdown(li, button);
                }
            });

            li.addEventListener("mouseleave", () => {

                if (
                    desktopQuery.matches &&
                    !li.contains(document.activeElement)
                ) {
                    closeDropdowns();
                }
            });

            /* Keyboard navigation */

            li.addEventListener("focusout", (event) => {

                if (!li.contains(event.relatedTarget)) {
                    li.classList.remove("is-open");

                    button.setAttribute(
                        "aria-expanded",
                        "false"
                    );
                }
            });

            button.addEventListener("keydown", (event) => {

                if (event.key === "ArrowDown") {

                    event.preventDefault();

                    openDropdown(li, button);

                    dropdown.querySelector("a")?.focus();
                }
            });

            menu.appendChild(li);
        });

        /* Mobile navigation */

        mobileButton.addEventListener("click", () => {

            const isOpen = mount.classList.toggle(
                "is-mobile-open"
            );

            mobileButton.setAttribute(
                "aria-expanded",
                String(isOpen)
            );

            if (!isOpen) {
                closeDropdowns();
            }
        });

        /* Close when clicking outside */

        document.addEventListener("click", (event) => {

            if (!mount.contains(event.target)) {

                closeDropdowns();

                mount.classList.remove("is-mobile-open");

                mobileButton.setAttribute(
                    "aria-expanded",
                    "false"
                );
            }
        });

        /* Escape key support */

        document.addEventListener("keydown", (event) => {

            if (event.key !== "Escape") {
                return;
            }

            const openDropdownItem = menu.querySelector(
                ".menu-item.is-open"
            );

            if (openDropdownItem) {

                openDropdownItem.querySelector(
                    "button.menu-link"
                )?.focus();

                closeDropdowns();

            } else if (
                mount.classList.contains("is-mobile-open")
            ) {

                mount.classList.remove("is-mobile-open");

                mobileButton.setAttribute(
                    "aria-expanded",
                    "false"
                );

                mobileButton.focus();
            }
        });

        /* Reset when changing screen size */

        window.matchMedia(
            "(max-width: 900px)"
        ).addEventListener("change", () => {

            closeDropdowns();

            mount.classList.remove("is-mobile-open");

            mobileButton.setAttribute(
                "aria-expanded",
                "false"
            );
        });

        mount.replaceChildren(mobileButton, menu);
    }

    if (document.readyState === "loading") {

        document.addEventListener(
            "DOMContentLoaded",
            initialiseNavigation
        );

    } else {

        initialiseNavigation();
    }

})();