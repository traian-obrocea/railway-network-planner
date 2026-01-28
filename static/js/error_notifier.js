htmx.on("htmx:responseError", (e) => {
    alert(e.detail.error)
})