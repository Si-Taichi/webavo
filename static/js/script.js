const input = document.getElementById('image-upload');
const preview = document.getElementById('imagePreview');

const boxes = {
    unripe: document.getElementById("boxUnripe"),
    ripe: document.getElementById("boxRipe"),
    overripe: document.getElementById("boxOverripe"),
    rot: document.getElementById("boxRot")
};

// Set color of individual boxes
function setBoxColor(stage, color) {
    if (boxes[stage]) {
        boxes[stage].style.background = color;
    }
}

function resetBoxes() {
    setUnripe("lightgray");
    setRipe("lightgray");
    setOverripe("lightgray");
    setRot("lightgray");
}

resetBoxes();

let lastScrollTop = 0;
const nav = document.getElementById('nav');

window.addEventListener('scroll', () => {
  const currentScroll = window.pageYOffset || document.documentElement.scrollTop;

  if (currentScroll > lastScrollTop) {
    // Scrolling down
    nav.classList.add('hidden-nav');
  } else {
    // Scrolling up
    nav.classList.remove('hidden-nav');
  }
  lastScrollTop = currentScroll <= 0 ? 0 : currentScroll; // For Mobile or negative scrolling
});

// Convenience functions
function setUnripe(color = "#02bd0b") { setBoxColor('unripe', color); }
function setRipe(color = "#016906") { setBoxColor('ripe', color); }
function setOverripe(color = "brown") { setBoxColor('overripe', color); }
function setRot(color = "red") { setBoxColor('rot', color); }

input.addEventListener('change', async function(event) {
    const file = event.target.files[0];

    if (file) {
        // preview image
        const reader = new FileReader();
        reader.onload = e => {
            preview.src = e.target.result;
            preview.style.display = 'block';
        };
        reader.readAsDataURL(file);

        // send to backend
        const formData = new FormData();
        formData.append("image", file);

        const response = await fetch("/predict", {
            method: "POST",
            body: formData
        });

        const result = await response.json();
        console.log(result);

        document.getElementById("Ripeness-Stage").textContent = result.stage;
        if(result.days_until_rot == 1)      {document.getElementById("Day-Until-Rot").textContent = result.days_until_rot + " day until rot";}
        else if(result.days_until_rot == 0) {document.getElementById("Day-Until-Rot").textContent = result.days_until_rot + " day until rot";}
        else                                {document.getElementById("Day-Until-Rot").textContent = result.days_until_rot + " days until rot";}
        Stage_Description = document.getElementById("Stage-Description")
        
        if (result.stage=="Unripe") {
            resetBoxes();
            document.getElementById("Ripeness-Stage").style.color = "#02bd0b";
            document.getElementById("Day-Until-Rot").style.color = "#02bd0b";
            Stage_Description.innerHTML = `
            Characteristics: Very firm, bright or dark green skin, doesn’t yield to gentle pressure.<br>
            Best for: Dicing for salads (holds shape well)<br>
            Slicing for sushi or poke bowls<br>
            Grilling or baking (doesn’t get mushy)`; 
            Stage_Description.style.color = "#02bd0b";
            setUnripe();
        }else if (result.stage=="Ripe") {
            resetBoxes();
            document.getElementById("Ripeness-Stage").style.color = "#016906";
            document.getElementById("Day-Until-Rot").style.color = "#016906";
            Stage_Description.innerHTML = `
            Characteristics: Soft when pressed, creamy texture, easy to scoop.<br>
            Best for: Guacamole, Spreading on toast, Smoothies, Dressings and sauces`; 
            Stage_Description.style.color = "#016906";
            setRipe();
        }else if (result.stage=="Overripe") {
            resetBoxes();
            document.getElementById("Ripeness-Stage").style.color = "brown";
            document.getElementById("Day-Until-Rot").style.color = "brown";
            Stage_Description.innerHTML = `
            Characteristics: Very soft, may appear slightly mushy but not spoiled. <br>
            Best for: Smoothies, Baked goods (muffins, brownies), Dips or spreads, Creamy sauces`; 
            Stage_Description.style.color = "brown";
            setOverripe();
        }else{
            resetBoxes();
            document.getElementById("Ripeness-Stage").style.color = "red";
            document.getElementById("Day-Until-Rot").style.color = "red"; 
            document.getElementById("Day-Until-Rot").textContent = result.days_until_rot;
            Stage_Description.innerHTML = `
            Characteristics: Sour or rotten smell, black watery spots, stringy black flesh.<br>
            Not suitable for consumption.`;
            Stage_Description.style.color = "red";
            setRot();
        }
    }
});
