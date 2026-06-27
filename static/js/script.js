// =========================================
// ACEIP JavaScript
// =========================================

document.addEventListener("DOMContentLoaded", function () {

    // ============================
    // Sidebar
    // ============================

    const menuBtn = document.getElementById("menuBtn");
    const sidebar = document.getElementById("sidebar");
    const overlay = document.getElementById("overlay");

    if (menuBtn && sidebar && overlay) {

        menuBtn.addEventListener("click", function () {

            sidebar.classList.add("active");
            overlay.classList.add("active");

        });

        overlay.addEventListener("click", function () {

            sidebar.classList.remove("active");
            overlay.classList.remove("active");

        });

        document.addEventListener("keydown", function (e) {

            if (e.key === "Escape") {

                sidebar.classList.remove("active");
                overlay.classList.remove("active");

            }

        });

    }

    // ============================
    // Profile Dropdown
    // ============================

    const profileBtn = document.getElementById("profileBtn");
    const profileDropdown = document.getElementById("profileDropdown");

    if (profileBtn && profileDropdown) {

        profileBtn.addEventListener("click", function (e) {

            e.stopPropagation();

            profileDropdown.classList.toggle("show");

        });

        document.addEventListener("click", function () {

            profileDropdown.classList.remove("show");

        });

    }

    // ============================
    // Enter Key Support
    // ============================

    const input = document.getElementById("userInput");

    if (input) {

        input.addEventListener("keypress", function (event) {

            if (event.key === "Enter") {

                sendMessage();

            }

        });

    }

});


// =========================================
// Chat Window
// =========================================

function toggleChat(){

const box=document.getElementById("chatBox");

if(box.style.display==="flex"){

box.style.display="none";

}
else{

box.style.display="flex";

}

}

async function sendMessage(){

const input=document.getElementById("userInput");

const messages=document.getElementById("messages");

const msg=input.value.trim();

if(msg==="") return;

messages.innerHTML+=`
<div class="user-message">${msg}</div>
`;

input.value="";

messages.scrollTop=messages.scrollHeight;

try{

const response=await fetch("/chat",{

method:"POST",

headers:{

"Content-Type":"application/json"

},

body:JSON.stringify({

message:msg

})

});

const data=await response.json();

messages.innerHTML+=`
<div class="bot-message">${data.reply}</div>
`;

messages.scrollTop=messages.scrollHeight;

}

catch{

messages.innerHTML+=`
<div class="bot-message">

⚠ Unable to connect.

</div>
`;

}

}

document.addEventListener("DOMContentLoaded",()=>{

const input=document.getElementById("userInput");

if(input){

input.addEventListener("keypress",function(e){

if(e.key==="Enter"){

sendMessage();

}

});

}

});


// =========================================
// Send Message
// =========================================

async function sendMessage() {

    const input = document.getElementById("userInput");
    const messages = document.getElementById("messages");

    if (!input || !messages) return;

    const message = input.value.trim();

    if (message === "") return;

    messages.innerHTML += `
        <div class="user-message">
            ${message}
        </div>
    `;

    input.value = "";

    messages.scrollTop = messages.scrollHeight;

    try {

        const response = await fetch("/chat", {

            method: "POST",

            headers: {

                "Content-Type": "application/json"

            },

            body: JSON.stringify({

                message: message

            })

        });

        const data = await response.json();

        messages.innerHTML += `
            <div class="bot-message">
                ${data.reply}
            </div>
        `;

    }

    catch (error) {

        messages.innerHTML += `
            <div class="bot-message">
                Unable to connect to ACEIP Support.
            </div>
        `;

    }

    messages.scrollTop = messages.scrollHeight;

}