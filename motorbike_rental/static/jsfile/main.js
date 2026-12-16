/**
 * UK Vehicle Registration Validation Module
 */

// Banned positional characters based on DVLA rules
const RESTRICTED_AREA_LETTERS = /[IQZ]/;
const RESTRICTED_SUFFIX_LETTERS = /[IQ]/;

// Core profanity/offensive substrings explicitly banned by DVLA across release windows
const BANNED_OFFENSIVE_PHRASES = [
  "ARS",
  "ASS",
  "BOM",
  "BNP",
  "CNT",
  "CUM",
  "DCK",
  "FAG",
  "FCK",
  "FUK",
  "GAY",
  "HEL",
  "JAD",
  "KLL",
  "NAZ",
  "NGR",
  "NOB",
  "PAK",
  "PED",
  "SHG",
  "SHT",
  "SEX",
  "VAG",
  "WNK",
];

const modal = document.getElementById("deleteModal");
const deleteForm = document.getElementById("deleteForm");
const modalText = document.getElementById("modalText");
const navLinks = document.getElementById("mnuMotorbikes");

const inputStatus = document.getElementById("searchStatus");
const statusSelect = document.getElementById("bike_status");
const bikeCards = document.querySelectorAll(".bikecard");

//const bikeCards = document.querySelectorAll(".motorbikescard");

const showAvailableMotorbikes = document.getElementById("btnAvailMotorbikes");
//const signin = document.getElementById("hyplinkSignin");
//const registration = document.getElementById("mnuRegistration");
const browsemotorbikes = document.getElementById("submnubikelisting");
const motorbikeStatus = document.getElementById("submnuMotorbikeStatus");

const browsemembers = document.getElementById("submnuMembersListing");
const showmembers = document.getElementById("btnshowMembers");

//const hiremotorbike = document.getElementById("btnHire");
const frmUser = document.getElementById("frmUserRegistration");
//const frmBike = document.getElementById("frmUserRegistration");

const usrpass = document.getElementById("userpassword");
const usrpass2 = document.getElementById("userpassword2");

//const btnDashBoard = document.getElementById("btnCancelUser");

const btnRate = document.getElementById("btnCalculateRate");
const startDate = document.getElementById("pickup_date");
const endDate = document.getElementById("return_date");
const rate = document.getElementById("bike_daily_rate");

const hamburger = document.getElementById("hamburger");
const menu = document.querySelector(".navigation-items");

const openHam = document.getElementById("openHam");
const closeHam = document.getElementById("closeHam");

hamburger.addEventListener("click", () => {
  menu.classList.toggle("active");

  if (menu.classList.contains("active")) {
    openHam.style.display = "none";
    closeHam.style.display = "inline";
  } else {
    openHam.style.display = "inline";
    closeHam.style.display = "none";
  }
});

document.querySelectorAll(".navigation-items a").forEach((link) => {
  link.addEventListener("click", () => {
    if (window.innerWidth > 768) return;

    switch (link.parentElement.id) {
      case "mnuSignin":
        closemenu();
        break;
      case "mnuRegistration":
        closemenu();
        break;
    }

    // Don't close the menu if this is a submenu heading
    if (this.parentElement.classList.contains("dropdownsubmenu")) {
      return;
    }

    closemenu();
    // menu.classList.remove("active");
    // openHam.style.display = "inline";
    // closeHam.style.display = "none";
  });
});

document.querySelectorAll(".dropdownsubmenu > a").forEach((link) => {
  link.addEventListener("click", function (e) {
    if (window.innerWidth <= 768) {
      e.preventDefault();

      const submenu = this.nextElementSibling;
      submenu.classList.toggle("show");
    }
  });
});

function closemenu() {
  menu.classList.remove("active");
  openHam.style.display = "inline";
  closeHam.style.display = "none";
}

class usrRegistration {
  validateName(usrname) {
    const trimmed = usrname.trim();
    if (!trimmed) {
      return { valid: false, message: "Name is required." };
    }

    if (trimmed.length < 2 || trimmed.length > 50) {
      return { valid: false, message: "Name must be 2-50 characters long." };
    }

    if (!/^[\p{L}\s'-]+$/u.test(trimmed)) {
      return {
        valid: false,
        message:
          "Name can only contain letters, spaces, hyphens, and apostrophes.",
      };
    }

    return { valid: true, message: "Valid name." };
  }

  validateforminput(frm) {
    for (var i = 0; i < frm.length; i++) {
      if (
        frm[i].type == "text" ||
        frm[i].type == "password" ||
        frm[i].type == "email" ||
        frm[i].type == "date"
      ) {
        if (frm[i].value == "") {
          this.highlightInput(frm[i]);
        }
      }
    }
  }

  highlightInput(elem) {
    elem.style.borderWidth = "2px";
    elem.style.borderColor = "#ff3c00";
  }

  validateEmail(value) {
    var input = document.createElement("input");

    input.type = "email";
    input.required = true;
    input.value = value;

    return typeof input.checkValidity === "function"
      ? input.checkValidity()
      : /\S+@\S+\.\S+/.test(value);
  }

  is18OrOlder = (dob) => {
    const birth = new Date(dob);
    const limit = new Date();
    limit.setFullYear(limit.getFullYear() - 18);
    return birth <= limit;
  };

  confirmpassword(pass1, pass2) {
    if (pass1 === pass2) {
      return true;
    } else {
      return false;
    }
  }

  isValidPhoneNumber(phone) {
    // Remove spaces, dashes, and parentheses
    phone = phone.replace(/[\s\-()]/g, "");

    return /^\+?[0-9]{10,15}$/.test(phone);
  }
}

function showError(message) {
  let statement = message;
  while (statement.includes("<br>")) {
    statement = statement.replace("<br>", "\n");
  }

  const errormsg = document.getElementById("errorModal");
  errormsg.style.display = "flex";
  errormsg.style.justifyContent = "center";
  errormsg.style.alignItems = "center";
  errormsg.style.textAlign = "center";
  errormsg.style.fontWeight = "bold";
  errormsg.style.fontSize = "16px";
  errormsg.style.color = "#ff3c00";
  errormsg.style.backgroundColor = "#f8d7da";
  errormsg.style.border = "1px solid #f5c6cb";
  errormsg.style.padding = "10px";
  errormsg.style.borderRadius = "5px";
  errormsg.style.boxShadow = "0 4px 8px rgba(0, 0, 0, 0.1)";
  errormsg.style.zIndex = "1000";
  errormsg.style.styleFloat = "left";

  //  document.querySelector("#errorModal p").innerText = statement;
  // document.querySelector("#errorModal p").style.float = "left";
  // document.getElementById("errorModal").style.display = "flex";

  //document.getElementById("#errorModal p").innerText = statement;
  //document.getElementById("#errorModal p").style.float = "left";
  // document.getElementById("#errorModal p").style.display = "flex";
  //document.getElementById("#errorModal p").style.fontWeight = "bold";
  //document.getElementById("#errorModal p").style.fontSize = "16px";
}

function showErrornew(message) {
  let statement = message;

  // Replace <br> with line breaks
  statement = statement.replace(/<br\s*\/?>/gi, "\n");

  const errormsg = document.getElementById("errorModal");
  const errorText = errormsg.querySelector("p");

  // Set the error message
  errorText.innerText = statement;

  // Display the modal
  errormsg.style.display = "flex";
  errormsg.style.justifyContent = "center";
  errormsg.style.alignItems = "center";

  // Style the message
  errorText.style.textAlign = "left";
  errorText.style.fontWeight = "bold";
  errorText.style.fontSize = "16px";
  errorText.style.color = "#ff3c00";

  // Style the modal
  errormsg.style.backgroundColor = "#f8d7da";
  errormsg.style.border = "1px solid #f5c6cb";
  errormsg.style.padding = "10px";
  errormsg.style.borderRadius = "5px";
  errormsg.style.boxShadow = "0 4px 8px rgba(0, 0, 0, 0.1)";
  errormsg.style.zIndex = "1000";
}

function showErrornew1(message) {
  let statement = message.replace(/<br\s*\/?>/gi, "\n");

  document.getElementById("errorMessage").innerText = statement;

  document.getElementById("errorModal").style.display = "flex";
}

function closeError() {
  document.getElementById("errorModal").style.display = "none";
}

function checkRegistration() {
  //const max = new UserRegistration("frmUserRegistration");
  const usrReg = new usrRegistration();
  let Proceed = true;
  let reginfo = "";

  const dob = document.getElementById("date_of_birth").value;
  if (!usrReg.is18OrOlder(dob)) {
    // document.getElementById("user_reg_info").innerText =
    //   "🏍 Create Account --- " + "You must be 18 or over to register";
    reginfo = reginfo + "- You must be 18 or over to register<br>";
    usrReg.highlightInput(document.getElementById("date_of_birth"));
    Proceed = false;
  }

  usrReg.validateforminput(frmUser);

  if (!usrReg.validateEmail(document.getElementById("useremail").value)) {
    // document.getElementById("useremail").value = "Not valid email";
    reginfo = reginfo + "- Not valid email <br>";
    usrReg.highlightInput(document.getElementById("useremail"));
    Proceed = false;
  }

  //check first name
  let name = document.getElementById("first_name");
  let strfname = name.value;
  let result = usrReg.validateName(strfname);

  if (!result.valid) {
    // document.getElementById("user_reg_info").innerText =
    //  "🏍 Create Account --- " + result.message;
    reginfo = reginfo + "- Not valid first name <br>";
    usrReg.highlightInput(document.getElementById("first_name"));
    Proceed = false;
  }

  name = document.getElementById("last_name");
  strfname = name.value;
  result = usrReg.validateName(strfname);

  if (!result.valid) {
    //document.getElementById("user_reg_info").innerText =
    //"🏍 Create Account --- " + result.message;
    reginfo = reginfo + "- Not valid last name <br>";
    usrReg.highlightInput(document.getElementById("last_name"));
    Proceed = false;
  }

  if (!usrReg.confirmpassword(usrpass.value, usrpass2.value)) {
    reginfo = reginfo + "- Not valid password <br>";
    usrReg.highlightInput(usrpass2);
    Proceed = false;
  }

  const phone = document.getElementById("phone_number");
  if (!usrReg.isValidPhoneNumber(phone.value)) {
    reginfo = reginfo + "- Not valid phone <br>";
    usrReg.highlightInput(phone);
    Proceed = false;
  }

  if (Proceed == true) {
    //alert("Go ahead submit the form");
    frmUser.method = "POST";
    //form.action = `/motorbikes/edit/${id}/`;

    frmUser.submit();
  } else {
    showError(reginfo);

    frmUser.preventDefault();
  }
  // return { Proceed: true, message: "Validation OK." };
}

function revealPassword(inputtype) {
  var x = inputtype;
  if (x.type === "password") {
    x.type = "text";
  } else {
    x.type = "password";
  }
}

/* Mobile Menu */
function toggleMenu() {
  navLinks.classList.toggle("active");
}

function toggleSubmenu(event) {
  event.preventDefault();
  const dropdown = event.target.parentElement;
  //dropdown.classList.toggle("active");

  switch (dropdown.id) {
    case "mnuAccessories":
      toggle_visibility("submnuAccessories");
      break;

    case "mnuMotorbikes":
      toggle_visibility("submnuMotorbikes");
      //alert("" + dropdown.id);
      break;

    case "mnuBookings":
      toggle_visibility("submnuBookings");
      break;

    case "mnuUsers":
      toggle_visibility("submnuUsers");
      break;
  }
}

function showLoginPopup(sectionname) {
  showprogSection(sectionname);
  togglePopup();
}

function togglePopup() {
  const overlay = document.getElementById("popupOverlay");
  overlay.classList.toggle("show");
  overlay.style.zIndex = 10;
  // showbikedetails(document.getElementById('motorbike-title'), this.parentElement.querySelector('img'));
}

function populateAvailableMotorbikes() {
  let elements = document.querySelectorAll("img");
  // let container = document.getElementById("bike-details");
  elements.forEach((element) => {
    element.addEventListener("click", function () {
      //  removeContainerChildren(container)
      // showbikedetails(container, element)
    });
  });
}

function toggleUserMenu(menu, bltoggle) {
  const bikeuserRole = document.getElementById("userRole").value;

  if (bltoggle == true) {
    if (bikeuserRole.toUpperCase() == "customer".toUpperCase()) {
      alert("Administrator access required.");
      menu.classList.add("disabled");
    }
  } else {
    menu.classList.remove("disabled");
  }
}

function toggle_visibility(id) {
  var e = document.getElementById(id);
  if (e.style.display == "block") {
    e.style.display = "none";
  } else {
    e.style.display = "block";
  }
}

function populateHiringForm(bikeid, container, bikeElement) {
  let data = bikeElement.dataset;

  document.getElementById("BikeHiring").style.display = "block";
  document.getElementById("motorbike-title").innerHTML =
    data.bikemake + " " + data.bikemodel + " " + data.bikeyear;

  togglePopup();
}

function showbikedetails(container, bikeElement) {
  let data = bikeElement.dataset;
  container["bike_make"].value = data.bikemake;
  container["bike_model"].value = data.bikemodel;
  container["bike_plate_number"].value = data.bikeplatenumber;
  container["bike_year"].value = data.bikeyear;
  container["bike_status"].value = data.bikestatus;
  container["bike_daily_rate"].value = data.bikedailyrate;

  container["bike_id"].value = data.bikeid;

  // alert(data.bikeid);
  //container["user_id"].value = JSON.parse(
  //  document.getElementById("user-id-data").textContent,
  // );

  var image = document.createElement("img");
  var imageParent = document.getElementById("divimg");
  image.id = "Id";
  image.className = "class";
  image.src = data.bikeimgsrc;
  imageParent.innerHTML = "";
  imageParent.appendChild(image);

  const frm = document.getElementById("frmMotorbikeHire");
  frm["bike_id"].value = data.bikeid;

  getUserCredentials();
  showprogSection("Motorbike_Hiring");
}

function showuserdetails(container, userElement) {
  //========= for testing =============
  /*
  for (const [key, value] of Object.entries(userElement.dataset)) {
    alert(key + ": " + value);
  }
 */

  let data = userElement.dataset;

  container["last_name"].value = data.userlastname;
  container["first_name"].value = data.userfirstname;
  container["email"].value = data.useremail;
  container["phone_number"].value = data.userphone;
  container["username"].value = data.username;
  //container["password"].value = data.userpassword;

  container["user_id"].value = data.userid;
  container["driving_licence_number"].value = data.userdrivinglicence;
  container["date_of_birth"].value = data.userdateofbirth;
  container["address"].value = data.useraddress;

  container["bikeusers"].options[container["bikeusers"].selectedIndex].text =
    data.userfirstname + " " + data.userlastname;

  container["role"].options[container["role"].selectedIndex].text =
    data.userrole;

  /*
  container.scrollIntoView({
    behavior: "smooth",
    block: "start",
  });
 */
  container["first_name"].focus();
  document.getElementById("frmUser").elements["first_name"].focus();

  /*
  var image = document.createElement("img");
  var imageParent = document.getElementById("divimg");
  image.id = "Id";
  image.className = "class";
  image.src = data.bikeimgsrc;
  imageParent.innerHTML = "";
  imageParent.appendChild(image);
  */
}

function execUserAction(frm, action) {
  frm.method = "POST";
  frm.action = action;
  frm.submit();
}

function DeleteRecord(container, strRecordname, Useraction) {
  modal.style.display = "flex";
  modalText.innerHTML = `Are you sure you want to delete
   <b>${strRecordname} </b>?`;

  const buttons = document.querySelectorAll(".modal-buttons button");

  //alert("" + Useraction);

  buttons.forEach((button) => {
    if (button.id === "btnDelete") {
      button.addEventListener("click", () => {
        container.method = "POST";
        container.action = Useraction;
        //container.action = `/motorbike_rental/delete_bikeuser/${id}/`;
        container.submit();
      });
    }

    if (button.id === "btnCancel") {
      button.addEventListener("click", () => {
        modal.style.display = "none";
      });
    }
  });
}

function DeleteUser(container, userid) {
  modal.style.display = "flex";
  modalText.innerHTML = `Are you sure you want to delete <b>${container["first_name"].value} ${container["last_name"].value}</b>?`;

  const buttons = document.querySelectorAll(".modal-buttons button");

  buttons.forEach((button) => {
    if (button.id === "btnDelete") {
      button.addEventListener("click", () => {
        container.method = "POST";
        container.action = `/motorbike_rental/delete_bikeuser/${userid}/`;
        container.submit();
      });
    }

    if (button.id === "btnCancel") {
      button.addEventListener("click", () => {
        modal.style.display = "none";
      });
    }
  });
}

function SaveUserChanges(frm) {
  const userid = frm.querySelector('input[name="user_id"]');
  const csrf = frm.querySelector('input[name="csrfmiddlewaretoken"]');

  //alert("User ID: " + userid.value + "\nCSRF Token: " + csrf.value);

  if (!csrf || csrf.value.trim() === "") {
    alert("CSRF token is missing or empty.");
    return;
  } else if (!userid || userid.value.trim() === "") {
    alert("USERID is missing or empty.");
    return;
  } else {
    event.preventDefault();
    frm.method = "POST";
    frm.action = `/motorbike_rental/edit_bikeuser/${userid.value}/`;

    frm.submit();
  }
}

function getuserbooking(frm, element) {
  let data = element.dataset;
  const bookingId = data.bookingId;

  event.preventDefault();
  frm.method = "POST";
  frm.action = `/motorbike_rental/show_booking_details/${bookingId}/`;
  frm.submit();
}

function getuserdetails(userElement) {
  const container = document.getElementById("frmUser");
  let data = userElement.dataset;

  /*
  for (const key in userElement.dataset) {
    alert(key + " = " + userElement.dataset[key]);
  }
  */

  container["user_id"].value = data.userid;
  container["last_name"].value = data.userlastname || "";

  container["first_name"].value = data.userfirstname;
  container["email"].value = data.useremail;
  container["phone_number"].value = data.userphone;
  container["username"].value = data.username;

  //container["password"].value = data.userpassword;
  //container["password2"].value = data.userpassword2;

  container["user_id"].value = data.userid;
  container["driving_licence_number"].value = data.userdrivinglicence;
  container["date_of_birth"].value = data.userdateofbirth;
  //container["role"].value = data.userrole;
  container["role"].options[container["role"].selectedIndex].text =
    data.userrole;
  container["address"].value = data.useraddress;

  container["bikeusers"].options[container["bikeusers"].selectedIndex].text =
    data.userfirstname + " " + data.userlastname;

  document.getElementById("frmUser")["first_name"].focus();

  showprogSection("Motorbike_Users");
}

class clsBooking {
  calculatePriceRate() {
    const start = new Date(startDate.value);
    const end = new Date(endDate.value);

    if (!startDate.value || !endDate.value)
      return {
        total_days: 0,
        total_price: 0,
        Proceed: false,
        message: "Both start date and end date can not be empty.",
      };

    if (end < start) {
      //alert("End date must be after the start date.");
      endDate.value = "";
      return {
        total_days: 0,
        total_price: 0,
        Proceed: false,
        message: "End date must be after the start date.",
      };
    }

    const oneDay = 1000 * 60 * 60 * 24;
    // +1 means pickup day counts as a rental day
    const rentalDays = Math.floor((end - start) / oneDay) + 1;
    const dailyRate = Number(rate.value);
    const total = rentalDays * dailyRate;

    return {
      total_days: rentalDays,
      total_price: total.toFixed(2),
      Proceed: true,
    };
  }
}

function calculateMotorbikeRate() {
  const objHire = new clsBooking();

  let result = objHire.calculatePriceRate();
  let total_Price = 0;
  const accessories = document.querySelectorAll('input[name="accessories"]');

  let accessoryPrice = 50; // £50 per accessory
  let totalAccessoryPrice = 0;
  let numAccessories = 0;

  // Add to your motorbike hire price
  let bikePrice = 200; // Base hire price
  let totalPrice = bikePrice + totalAccessoryPrice;

  if (result.Proceed == true) {
    accessories.forEach((accessory) => {
      if (accessory.checked) {
        numAccessories++;
        totalAccessoryPrice += accessoryPrice;
      }
    });

    const usraccessory = document.getElementById("numaccessory");
    const accessorycost = document.getElementById("accessorycost");
    const basehirecost = document.getElementById("basehirecost");

    totalPrice =
      Number(totalPrice) + Number(result.total_price) + totalAccessoryPrice;
    result.total_price = totalPrice;

    document.getElementById("numaccessory").textContent = numAccessories;
    document.getElementById("accessorycost").textContent =
      "£" + totalAccessoryPrice.toFixed(2);
    document.getElementById("basehirecost").textContent = "£" + bikePrice;
  } else {
    // alert(result.message);
    result.total_days = 0;
    result.total_price = 0;

    accessoryPrice = 0;
    totalAccessoryPrice = 0;
    numAccessories = 0;
    bikePrice = 0;
    totalPrice = 0;
  }

  document.getElementById("total_days").value = result.total_days;
  document.getElementById("total_price").value = result.total_price;

  return {
    Days: result.total_days,
    Total: result.total_price,
  };
}

function removeContainerChildren(container) {
  while (container.firstChild) {
    container.removeChild(container.firstChild);
  }
}

function makeaselection(option) {
  // alert("You have selected " + option);

  switch (option) {
    case "availablebikelisting":
      showprogSection("Motorbike_Listing");
      break;

    case "motorbikelistingstatus":
      showprogSection("Motorbike_Listing");
      break;

    case "allmotorbikelisting":
      showprogSection("Motorbike_Users_Listing");
      break;

    case "viewmotorbikebooking":
      showprogSection("Motorbike_Hiring_Progress");
      break;

    case "motorbikebikehiring":
      showprogSection("Motorbike-Hiring");
      break;

    case "motorbikemembers":
      showprogSection("Motorbike_Users_Listing");
      break;

    case "userdetails":
      break;

    case "driverlisting":
      break;

    case "userregistration":
      showprogSection("User_Registration");
      break;

    case "MotorbikeManagement":
      showprogSection("Motorbike_Management_Section");
      break;
  }
}

function closeMotorbikeform(sectionname) {
  //alert("You have selected " + sectionname);
  showprogSection(sectionname);
  //alert("You have selected " + sectionname);
  document.getElementById(sectionname).style.display = "none";
}

function cancelSection(sectionname) {
  var oSection = document.getElementsByTagName("section");
  for (var i = 0; i < oSection.length; i++) {
    if (oSection[i].id == sectionname) {
      oSection[i].style.display = "none";
    }
  }
  return oSection;
}

function confirmRegistration() {
  attendeeReg.name = document.getElementById("regname").value.trim();
  attendeeReg.email = document.getElementById("regemail").value.trim();
  attendeeReg.dateRegistered = new Date().toLocaleDateString();

  if (!isValidEmail(attendeeReg.email)) {
    alert("Please enter a valid email address");
    return;
  }

  if (!attendeeReg.name || !attendeeReg.email) {
    alert("Please fill in all required fields for both name and email");
    return;
  }

  if (!isValidLetter(attendeeReg.name)) {
    alert("Please enter a valid name (letters and spaces only)");
    return;
  }

  attendeeReg.register({
    name: attendeeReg.name,
    email: attendeeReg.email,
    dateRegistered: attendeeReg.dateRegistered,
  });

  alert("Registration successful! Welcome " + attendeeReg.name);

  document.getElementById("regname").value = "";
  document.getElementById("regemail").value = "";
  getSiteEvent("SiteRegistration", "none");
}

function showprogSection(sectionId) {
  console.log("Clicked:", sectionId);

  document.querySelectorAll(".content-section").forEach((section) => {
    console.log("Hiding:", section.id);
    section.style.display = "none";
  });

  document.getElementById(sectionId).style.display = "block";
}

function DeleteMotorbike(container) {
  let data = container.dataset;
  modal.style.display = "flex";
  modalText.innerHTML = `Are you sure you want to delete motorbike Make: <b>${data.bikemake}</b> Model:<b>${data.bikemodel}</b>?`;
  const buttons = document.querySelectorAll(".modal-buttons button");

  buttons.forEach((button) => {
    if (button.id === "btnDelete") {
      button.addEventListener("click", () => {
        deleteForm.method = "POST";
        deleteForm.action = `/motorbike_rental/delete_motorbike/${data.bikeid}/`;

        deleteForm.submit();
      });
    }

    if (button.id === "btnCancel") {
      button.addEventListener("click", () => {
        modal.style.display = "none";
      });
    }
  });
}

function checkRegistrationnew() {
  //const max = new UserRegistration("frmUserRegistration");
  const usrReg = new usrRegistration();
  let Proceed = true;
  let reginfo = "";

  const dob = document.getElementById("date_of_birth").value;
  if (!usrReg.is18OrOlder(dob)) {
    // document.getElementById("user_reg_info").innerText =
    //   "🏍 Create Account --- " + "You must be 18 or over to register";
    reginfo = reginfo + "- You must be 18 or over to register<br>";
    usrReg.highlightInput(document.getElementById("date_of_birth"));
    Proceed = false;
  }

  usrReg.validateforminput(frmUser);

  if (!usrReg.validateEmail(document.getElementById("useremail").value)) {
    // document.getElementById("useremail").value = "Not valid email";
    reginfo = reginfo + "- Not valid email <br>";
    usrReg.highlightInput(document.getElementById("useremail"));
    Proceed = false;
  }

  //check first name
  let name = document.getElementById("first_name");
  let strfname = name.value;
  let result = usrReg.validateName(strfname);

  if (!result.valid) {
    // document.getElementById("user_reg_info").innerText =
    //  "🏍 Create Account --- " + result.message;
    reginfo = reginfo + "- Not valid first name <br>";
    usrReg.highlightInput(document.getElementById("first_name"));
    Proceed = false;
  }

  name = document.getElementById("last_name");
  strfname = name.value;
  result = usrReg.validateName(strfname);

  if (!result.valid) {
    //document.getElementById("user_reg_info").innerText =
    //"🏍 Create Account --- " + result.message;
    reginfo = reginfo + "- Not valid last name <br>";
    usrReg.highlightInput(document.getElementById("last_name"));
    Proceed = false;
  }

  if (!usrReg.confirmpassword(usrpass.value, usrpass2.value)) {
    reginfo = reginfo + "- Not valid password <br>";
    usrReg.highlightInput(usrpass2);
    Proceed = false;
  }

  const phone = document.getElementById("phone_number");
  if (!usrReg.isValidPhoneNumber(phone.value)) {
    reginfo = reginfo + "- Not valid phone <br>";
    usrReg.highlightInput(phone);
    Proceed = false;
  }

  if (Proceed == true) {
    //alert("Go ahead submit the form");
    frmUser.method = "POST";
    //form.action = `/motorbikes/edit/${id}/`;

    frmUser.submit();
  } else {
    showError(reginfo);

    frmUser.preventDefault();
  }
  // return { Proceed: true, message: "Validation OK." };
}

function checkEmptyFields(frm) {
  let emptyFields = [];
  const usrReg = new usrRegistration();

  const fields = frm.querySelectorAll("input, select, textarea");

  fields.forEach((field) => {
    // Ignore hidden fields, buttons and CSRF tokens
    if (
      field.type === "hidden" ||
      field.type === "password" ||
      field.type === "submit" ||
      field.type === "button" ||
      field.type === "reset"
    ) {
      return;
    }

    // Ignore elements marked with data-skip-validation
    if (field.hasAttribute("data-skip-validation")) {
      return;
    }

    // Check checkbox and radio buttons
    if (field.type === "checkbox" || field.type === "radio") {
      if (field.required && !field.checked) {
        emptyFields.push(field.name);
      }
      return;
    }

    // Check other fields
    if (field.value.trim() === "") {
      emptyFields.push(field.name || field.id);
      usrReg.highlightInput(field);
    }
  });

  return emptyFields;
}

function validateUserAccount(frm) {
  const emptyFields = checkEmptyFields(frm);

  if (emptyFields.length > 0) {
    let reginfo =
      "Please complete these fields boxed in red: " + emptyFields.join(", ");
    // alert("Please complete these fields: " + emptyFields.join(", "));
    showErrornew1(reginfo);
    return false;
  }

  return true;
}

function AddBikeUser(frm) {
  // Validate the form before submitting
  if (!validateUserAccount(frm)) {
    return false;
  }

  frm.method = "POST";
  frm.action = `/motorbike_rental/add_bikeuser/`;
  frm.submit();
}

function clearformdata(frm) {
  const formData = new FormData(frm);
  const inputs = frm.querySelectorAll("input");

  inputs.forEach((input) => {
    // CRUCIAL: Do not wipe out Django's CSRF token
    if (input.name === "csrfmiddlewaretoken") {
      return;
    }

    // CRUCIAL: Do not wipe out bike_id
    if (input.name === "bike_id") {
      return;
    }

    // Skip submit or reset buttons so they don't break
    if (input.type !== "submit" && input.type !== "button") {
      input.value = "";
      input.readOnly = false;
    }
  });

  // FIX: Reset any <select> tags inside this form back to the first placeholder option
  const selects = frm.querySelectorAll("select");
  // alert("Resetting " + selects.length + " select elements.");
  selects.forEach((select) => {
    select.selectedIndex = -1; // Forces it back not to "-- Choose a status --"
  });
}

function showMotorbikedetails(dataContainer) {
  //document.getElementById("edit-add-ModalTitle").innerHTML =
  //   "✏️ Edit Motorbike";

  const container = document.getElementById("frmMotorbikeDetails");
  //alert(container.id + " " + dataContainer.id);

  let data = dataContainer.dataset;

  container["bike_make"].value = data.bikemake;
  container["bike_model"].value = data.bikemodel;

  container["bike_plate_number"].value = data.bikeplatenumber;
  container["bike_year"].value = data.bikeyear;

  container["bike_imgsrc"].value = data.bikeimgsrc;

  container["bike_status"].value = data.bikestatus;
  container["bike_daily_rate"].value = data.bikedailyrate;
  container["bike_id"].value = data.bikeid;

  container["imgbike"].src = data.bikeimgsrc;

  /*
  var image = document.createElement("img");
  var imageParent = document.getElementById("divimg");
  image.id = "Id";
  image.className = "class";
  image.src = data.bikeimgsrc;
  imageParent.innerHTML = "";
  imageParent.appendChild(image);
  alert(data.bikeimgsrc);
  */

  /*
  const myForm = document.getElementById("frmMotorbikeDetails");
  const formData = new FormData(myForm);

  // Loop through the key/value pairs directly
  formData.forEach((value, key) => {
    alert(`${key}: ${value}`);
  });
  */
  showprogSection("Bike_Details_Section");
}

/*
 * Validates if a string ia valid year.
 * Example format: e.g 2023
 * @param {string} value - The input string to test.
 * @returns {boolean} True if the format matches perfectly, false otherwise.
 */

function getValidYear(yearInput) {
  // 1. Guard clause: Stop early if the element doesn't exist
  if (!yearInput) {
    return { isValid: false, error: "Year input field not found." };
  }

  // 2. Safely read and trim the value (Now scoped to the entire function)
  const yearValue = yearInput.value.trim();

  // 3. Regex for exactly 4 digits
  const yearRegex = /^[0-9]{4}$/;
  const currentYear = new Date().getFullYear();

  // 4. Validate the string format
  if (!yearRegex.test(yearValue)) {
    yearInput.focus();
    return {
      isValid: false,
      error: "Please enter a valid 4-digit year (e.g., 2023).",
    };
  }

  // 5. Validate the logical age limits
  const parsedYear = parseInt(yearValue, 10);
  if (parsedYear < 1900 || parsedYear > currentYear + 1) {
    yearInput.focus();
    return {
      isValid: false,
      error: `Year must be between 1900 and ${currentYear + 1}.`,
    };
  }

  // 6. Success return (yearValue is safely accessible here now)
  return {
    isValid: true,
    cleanedValue: parsedYear, // Returning as a number is cleaner for database/math use
  };
}

function getValidRate(rateInput) {
  // 1. Check if the input element actually exists
  if (!rateInput) {
    return { isValid: false, error: "Input field not found." };
  }

  // 2. Fetch and trim value (Now scoped to the whole function)
  const rateValue = rateInput.value.trim();

  // 3. Regex for positive numbers, allowing up to two optional decimal places
  const rateRegex = /^[0-9]+(?:\.[0-9]{1,2})?$/;

  // Validate format
  if (!rateRegex.test(rateValue)) {
    rateInput.focus();
    return {
      isValid: false,
      error: "Please enter a valid rental rate (e.g., 45 or 45.99).",
    };
  }

  // 4. Validate value logic
  const parsedRate = parseFloat(rateValue);
  if (parsedRate <= 0) {
    rateInput.focus();
    return {
      isValid: false,
      error: "Rental rate must be greater than 0.",
    };
  }

  // 5. Success return (rateValue is safely accessible here now)
  return {
    isValid: true,
    cleanedValue: parsedRate, // Returning it as a clean number is usually better for math later
  };
}

function validateMotorbikeDetails(frm) {
  let userInput = frm.bike_plate_number;

  let validInput = validateUkRegistration(userInput.value);

  if (!validInput.isValid) {
    alert(validInput.error);
    userInput.focus();
    return {
      isValid: false,
      error: validInput.error,
    };
    //return;
  }

  userInput = frm.bike_year;
  validInput = getValidYear(userInput);

  if (!validInput.isValid) {
    alert(validInput.error);
    userInput.focus();
    return {
      isValid: false,
      error: validInput.error,
    };
  }

  userInput = frm.bike_daily_rate;
  validInput = getValidRate(userInput);

  // Check if validation failed
  if (!validInput.isValid) {
    alert(validInput.error); // 2. SHOW the error message to the user!
    userInput.focus();
    return {
      isValid: false,
      error: validInput.error,
    };
  }

  // Update input text layout seamlessly for the user
  userInput.value = validInput.cleanedValue;

  return {
    isValid: true,
    cleanedValue: validInput.cleanedValue,
  };
}

function checkEmptyFormFields(formElement) {
  // 1. Guard clause: Stop if the form element wasn't passed correctly
  if (!formElement) return false;

  // 2. Loop through all controls inside the form
  for (const element of formElement.elements) {
    // 3. Skip items that shouldn't be validated (buttons, CSRF tokens, hidden IDs)

    if (
      element.type === "button" ||
      element.type === "submit" ||
      element.type === "hidden" ||
      element.name === "csrfmiddlewaretoken"
    ) {
      continue;
    }

    // 4. Check if the field is empty or contains only spaces
    if (element.value.trim() === "") {
      // Get a clean name to show the user (using the closest label text or the input name)
      const label =
        element
          .closest(".form-group")
          ?.querySelector("label")
          ?.textContent.trim() ||
        element.name ||
        "Required field";

      alert(`The "${label}" field cannot be empty.`);
      element.focus();
      return false; // Stop the loop and return false immediately on the first error
    }
  }

  // 5. If the loop completes without hitting an empty value, the form is valid
  return true;
}

function returnDashBoard(frm) {
  frm.method = "POST";
  frm.action = `/motorbike_rental/go_dashboard/`;
  frm.submit();
}

function AddMotorbike(frm) {
  // Run the dynamic empty loop checker
  if (!checkEmptyFormFields(frm)) {
    return; // Stop right here if any field was empty
  }

  const proceed = validateMotorbikeDetails(frm);

  if (!proceed.isValid) {
    event.preventDefault(); // STOP form submission
    alert(proceed.error); // Show the specific error message returned
  } else {
    frm.method = "POST";
    frm.action = `/motorbike_rental/add_motorbike/`;
    frm.submit();
  }
}

function EditMotorbike(frm) {
  alert("Editing Motorbike");

  // Run the dynamic empty loop checker
  if (!checkEmptyFormFields(frm)) {
    return; // Stop right here if any field was empty
  }

  const proceed = validateMotorbikeDetails(frm);

  //alert(proceed.isValid);

  if (!proceed.isValid) {
    event.preventDefault(); // STOP form submission
    alert(proceed.error); // Show the specific error message returned
  } else {
    frm.method = "POST";
    frm.action = `/motorbike_rental/edit_motorbike/${frm.bike_id.value}/`;
    frm.submit();
  }
}

function openModal(bikeId, bikeName) {
  showprogSection("Motorbike_Management_Section");
  modal.style.display = "flex";
  modalText.innerHTML = `Are you sure you want to delete <b>${bikeName}</b>?`;
  deleteForm.action = `/motorbikes/delete/${bikeId}/`;
}

function closeModal() {
  modal.style.display = "none";
}

function clearSearchInput(searchInput, listContainer) {
  searchInput.value = "";
  const paragraphs = listContainer.querySelectorAll("p");
  paragraphs.forEach((p) => {
    p.style.display = "block";
    p.style.backgroundColor = "";
  });
}

function logOutUser(event, frm) {
  event.preventDefault();
  frm.submit();
  // document.getElementById("" + frm.id).submit();
}

function loginUser(frm) {
  const email = frm.email.value.trim();
  const password = frm.password.value.trim();

  const csrf = frm.querySelector('input[name="csrfmiddlewaretoken"]');

  if (!email || !password) {
    alert("Please enter both an email and password.");
    return false;
  } else if (!csrf) {
    alert("No CSRF token found.");
    return;
  } else {
    //event.preventDefault();
    frm.method = "POST";
    frm.action = "/motorbike_rental/login/";
    frm.submit();
  }
}

function validateDates(pickupDateStr, returnDateStr) {
  // 1. Get today's date at midnight (local time)
  const today = new Date();
  today.setHours(0, 0, 0, 0);

  // 2. Parse the input strings (expects "YYYY-MM-DD" format)
  // Adding 'T00:00:00' prevents timezone shifting bugs
  const pickupDate = new Date(`${pickupDateStr}T00:00:00`);
  const returnDate = new Date(`${returnDateStr}T00:00:00`);

  // 3. Check if dates are valid
  if (isNaN(pickupDate) || isNaN(returnDate)) {
    return {
      valid: false,
      message: "Please select both pickup and return dates.",
    };
  }

  // 4. Check that pickup date is not in the past
  if (pickupDate < today) {
    return { valid: false, message: "Pickup date cannot be in the past." };
  }

  // 5. Check that return date is not before the pickup date
  if (returnDate < pickupDate) {
    return {
      valid: false,
      message: "Return date cannot be earlier than the pickup date.",
    };
  }

  return { valid: true, message: "Dates are valid." };
}

//const result = validateDates("2026-11-20", "2026-11-25");
//console.log(result.valid); // true
//console.log(result.message); // "Dates are valid."

function HireMotorbike(frm) {
  /*
  const bikeUserId = JSON.parse(
    document.getElementById("user-id-data").textContent,
  );
  const bikeUsername = JSON.parse(
    document.getElementById("user-username-data").textContent,
  );
  const bikeUserRole = JSON.parse(
    document.getElementById("user-role-data").textContent,
  );

  // Now you can freely use them in your front-end scripts:
  alert(
    `Logged in as: ${bikeUsername} (ID: ${bikeUserId}) with role: ${bikeUserRole}`,
  );

  */

  const result = validateDates(
    frm["pickup_date"].value,
    frm["return_date"].value,
  );
  if (result.valid) {
    frm.method = "POST";
    frm.action = `/motorbike_rental/hire_motorbike/${frm["bike_id"].value}/`;
    frm.submit();
  } else {
    alert(result.message);
  }
}

function updateMotorbikeStatus(frm) {
  showprogSection("Motorbike_Booking_Progress");
}

function loadMotorbikeBooking(frm) {
  event.preventDefault();
  frm.method = "POST";
  frm.action = `/motorbike_rental/booking_details/${frm["bike_id"].value}/`;
  frm.submit();
  showprogSection("Motorbike_Booking");
}

function viewMotorbikeBooking(frm) {
  showprogSection("Motorbike_Booking");
}

function getUserAccount() {
  const frm = document.getElementById("frmUser");
  const userId = frm.elements["bikeusers"].value;

  if (!userId) {
    return;
  }

  fetch(`/motorbike_rental/get_bikeuser_details/${userId}/`)
    .then((response) => {
      if (!response.ok) {
        throw new Error("Could not retrieve user details");
      }

      return response.json();
    })
    .then((data) => {
      frm.elements["last_name"].value = data.last_name;
      frm.elements["first_name"].value = data.first_name;
      frm.elements["email"].value = data.email;
      frm.elements["phone_number"].value = data.phone_number;
      frm.elements["username"].value = data.username;
      //frm.elements["password"].value = data.password;
      //frm.elements["phone_number"].value = data.phone_number;
      frm.elements["driving_licence_number"].value =
        data.driving_licence_number;
      frm.elements["date_of_birth"].value = data.birthdate;
      frm.elements["role"].value = data.role;
      frm.elements["address"].value = data.address;
      frm.elements["user_id"].value = data.userid;
      //alert(data.role);
    })

    .catch((error) => {
      console.error("Error fetching user details:", error);
    });
}

function getUserHireDetails() {
  const frm = document.getElementById("frmMotorbikeHire");
  const userId = frm.elements["bikeusers"].value;

  if (!userId) {
    return;
  }

  fetch(`/motorbike_rental/get_bikeuser_details/${userId}/`)
    .then((response) => {
      if (!response.ok) {
        throw new Error("Could not retrieve user details");
      }

      return response.json();
    })
    .then((data) => {
      document.getElementById("logemail").value = data.email;
      document.getElementById("logphone").value = data.phone_number;
      document.getElementById("loglicence").value = data.driving_licence_number;

      if (
        (document.getElementById("userRole").value || "").toLowerCase() ===
        "admin"
      ) {
        document.getElementById("divlogfullname").style.display = "none";
      }
    })

    .catch((error) => {
      console.error("Error fetching user details:", error);
    });
}

function getUserCredentials() {
  const frm = document.getElementById("frmMotorbikeHire");

  fetch("/motorbike_rental/get_user_details/")
    .then((response) => response.json())
    .then((data) => {
      document.querySelector("[id='logfull_name']").value = data.full_name;
      document.querySelector("[id='logemail']").value = data.email;
      document.querySelector("[id='logphone']").value = data.phone;
      document.querySelector("[id='loglicence']").value = data.licence;
    });
}

function UserHiringMotorbike(frm) {
  // Run the dynamic empty loop checker
  if (!checkEmptyFormFields(frm)) {
    return; // Stop right here if any field was empty
  }

  const proceed = validateMotorbikeDetails(frm);

  if (!proceed.isValid) {
    event.preventDefault(); // STOP form submission
    alert(proceed.error); // Show the specific error message returned
  } else {
    frm.method = "POST";
    frm.action = `/motorbike_rental/hire_motorbike/${frm["bike_id"].value}/`;
    frm.submit();
  }
}

function searchItems(searchInput, listContainer) {
  const filterText = searchInput.toLowerCase();
  const items = listContainer.querySelectorAll("p");

  if (!filterText?.trim()) {
    //alert("Data is missing, null, undefined, or empty!");
    searchDivItems(filterText, listContainer);
    return; // Exit early if input is empty or whitespace
  }

  switch (listContainer.id) {
    case "userlist":
      // clear previous highlights and show all items before searching
      searchDivItems(filterText, listContainer);

      break;
    case "bikeTable":
      searchMotorbikes();
      break;

    case "divuserlist":
      //alert("Searching in divuserlist");
      // clear previous highlights and show all items before searching
      searchDivItems(filterText, listContainer);
      //clearSearchInput(searchInput, listContainer);
      break;
  }
}

// 2. Main reusable function to execute the text search

function searchDivItems(searchInput, listContainer) {
  // Grab search value and force lowercase for case-insensitivity
  const filterText = searchInput.toLowerCase();

  // Target paragraph elements strictly contained within our container layout
  const paragraphs = listContainer.querySelectorAll("p");
  //const paragraphs = listContainer.querySelectorAll("#divuserlist .card-info");

  let found = false;

  paragraphs.forEach((p) => {
    p.style.display = "block";
    p.style.backgroundColor = ""; // Reset background color
    p.style.color = "";
  });

  const resultsContainer = document.getElementById("resultsContainer");
  const headingResults = document.getElementById("headingResults");

  resultsContainer.innerHTML = "";
  headingResults.innerHTML = "";

  // Loop through every text block inside the container
  paragraphs.forEach((p) => {
    const itemText = p.textContent.toLowerCase();
    //alert("Content: " + itemText + " item" + filterText);
    // Check if paragraph text includes our search string
    if (itemText.includes(filterText) && filterText.trim() !== "") {
      //let data = p.dataset;
      found = true;
      p.style.display = "block"; // Display match
      p.style.backgroundColor = "#6c63ff"; // Highlight match
      p.style.color = "white";
      p.style.fontFamily = "Montserrat, sans-serif";
      p.style.fontWeight = "200";

      displayresult(resultsContainer, p);

      /*
      p.scrollIntoView({
        behavior: "smooth",
        block: "center",
      });
      */
      //result = "<br>" + p;

      // p.setAttribute("tabindex", "-1");
      // p.focus();

      return; // Exit the current iteration early since we found a match
    }
  });

  if (found == false) {
    resultsContainer.innerHTML = "";
    headingResults.innerHTML = "";

    clearformdata(document.getElementById("frmUser"));

    document.getElementById("frmUser").elements["bikeusers"].options[
      document.getElementById("frmUser")["bikeusers"].selectedIndex
    ].text = "";
    document.getElementById("frmUser").elements["role"].options[
      document.getElementById("frmUser")["role"].selectedIndex
    ].text = "";
  } else {
    const heading = document.createElement("h2");

    heading.textContent = "Double Click to View User Account Details";

    heading.style.color = "white";
    heading.style.padding = "10px";
    heading.style.backgroundColor = "#493399";
    heading.style.borderRadius = "8px";

    headingResults.appendChild(heading);
  }
}

function displayresult(resultsContainer, p) {
  const result = document.createElement("p");
  result.innerHTML = p.innerHTML;

  result.style.display = "block";
  result.style.backgroundColor = p.style.backgroundColor;
  result.style.color = p.style.color;
  result.style.backgroundColor = "#6c63ff";

  result.style.display = "block";
  result.style.padding = "10px";
  result.style.cursor = "pointer";

  // Mouse over event
  result.addEventListener("mouseover", function () {
    result.style.backgroundColor = "#493399";
    result.style.color = "#ffffff";
  });

  // Mouse out event
  result.addEventListener("mouseout", function () {
    result.style.backgroundColor = p.style.backgroundColor || "#ffffff";
    result.style.color = p.style.color || "#333333";
  });

  result.addEventListener("click", function () {
    let data = p.dataset;

    showuserdetails(
      document.getElementById("frmUser"),
      document.getElementById(`selecteduser${data.userid}`),
    );
  });

  resultsContainer.appendChild(result);
}

function searchMotorbikes() {
  const filter = searchInput.value.toLowerCase();

  const rows = document.querySelectorAll("#bikeTable tbody tr");

  rows.forEach((row) => {
    const text = row.innerText.toLowerCase();

    if (text.includes(filter)) {
      row.style.display = "";
      row.style.backgroundColor = "#fff3cd";
    } else {
      row.style.display = "none";
    }
  });
}

// Window Keydown Event
window.addEventListener("keydown", function (event) {
  //alert("Key pressed: " + event.key + " | Target ID: " + event.target.id);
  if (event.key === "Enter") {
    // alert("Enter key pressed! ID: " + event.target.id);

    // Check the ID of the element that triggered the Enter key
    switch (event.target.id) {
      case "searchInput":
        //alert("Enter pressed inside the Search Box!");
        searchMotorbikes(); // Triggers your search function
        break;

      case "searchStatus":
        //alert("Enter pressed inside the Search Box!");
        filterMotorbikes(); // Triggers your search function
        break;
    }
  }
});

startDate.addEventListener("change", function () {
  calculateMotorbikeRate();
});

endDate.addEventListener("change", function () {
  calculateMotorbikeRate();
});

showAvailableMotorbikes.addEventListener("click", function () {
  //makeaselection("availablebikelisting");
  makeaselection("MotorbikeManagement");
});

document.addEventListener("DOMContentLoaded", () => {
  if (showmembers) {
    showmembers.addEventListener("click", function () {
      makeaselection("allmotorbikelisting");
    });
  }

  if (browsemotorbikes) {
    browsemotorbikes.addEventListener("click", function () {
      makeaselection("MotorbikeManagement");
    });
  }
});

usrpass.addEventListener("click", function () {
  revealPassword(document.getElementById("userpassword"));
});

usrpass2.addEventListener("click", function () {
  revealPassword(document.getElementById("userpassword2"));
});

document
  .getElementById("btnCancelUser")
  .addEventListener("click", function (event) {
    // Hide the div the search box and user list
    //document.getElementById("divUserSearch").style.display = "none";
    //document.getElementById("userlist").style.display = "none";

    returnDashBoard(document.getElementById("frmUser"));
  });

document
  .getElementById("btnCancelUser")
  .addEventListener("click", function (event) {
    // Hide the div the search box and user list
    //document.getElementById("divUserSearch").style.display = "none";
    //document.getElementById("userlist").style.display = "none";

    returnDashBoard(document.getElementById("frmUser"));
  });
document
  .getElementById("btnCancelUser")
  .addEventListener("click", function (event) {
    // Hide the div the search box and user list
    //document.getElementById("divUserSearch").style.display = "none";
    //document.getElementById("userlist").style.display = "none";

    returnDashBoard(document.getElementById("frmUser"));
  });

/*
btnRate.addEventListener("click", function () {
  calculateMotorbikeRate();
});
*/

usrpass2.addEventListener("input", () => {
  if (usrpass.value === usrpass2.value) {
    // message.textContent = "✓ Passwords match";
  } else {
    // message.textContent = "✗ Passwords do not match";
  }
});

function filterMotorbikes() {
  const query = searchStatus.value.trim().toLowerCase();
  const selectedStatus = statusSelect.value.trim().toLowerCase();

  bikeCards.forEach((card) => {
    const bikeImage = card.querySelector("img");
    if (!bikeImage) return;

    const make = (bikeImage.dataset.bikemake || "").toLowerCase();
    const model = (bikeImage.dataset.bikemodel || "").toLowerCase();

    // Check make/model search
    const matchesSearch = make.includes(query) || model.includes(query);

    // Get booking statuses inside the card
    const bookingStatuses = card.querySelectorAll(".status");

    let matchesStatus = selectedStatus === "" || selectedStatus === "all";

    bookingStatuses.forEach((element) => {
      //alert("");
      const status = element.textContent.trim().toLowerCase();

      if (status === selectedStatus) {
        matchesStatus = true;
      }
    });

    // Display matching cards
    card.style.display = matchesSearch && matchesStatus ? "" : "none";
  });
}

function filterMotorbikesold() {
  //alert("Filtering motorbikes based on search and status selection.");
  const query = searchStatus.value.trim().toLowerCase();
  const selectedStatus = statusSelect.value.trim().toLowerCase();

  bikeCards.forEach((card) => {
    //alert("Filtering bike cards based on search and status selection.");
    // Targets the image tag inside each card holding the data attributes
    const bikeImage = card.querySelector("img");
    if (!bikeImage) return;

    // Extract attributes from your existing custom data attributes
    const make = (bikeImage.getAttribute("data-bikemake") || "").toLowerCase();
    const model = (
      bikeImage.getAttribute("data-bikemodel") || ""
    ).toLowerCase();
    const status = (
      bikeImage.getAttribute("data-bikestatus") || ""
    ).toLowerCase();

    // Check text matches against Make OR Model
    const matchesSearch = make.includes(query) || model.includes(query);

    // Check status matches dropdown (if dropdown is empty/cleared, ignore status check)
    const matchesStatus = !selectedStatus || status === selectedStatus;

    // Display the card only if it satisfies both the text and dropdown rules
    if (matchesSearch && matchesStatus) {
      card.style.display = "block";
    } else {
      card.style.display = "none";
    }

    alert("" + status);

    if (selectedStatus == "Pending") {
      alert("found");
    }
  });
}

// Bind events to listen for instant user actions
inputStatus.addEventListener("input", filterMotorbikes);
statusSelect.addEventListener("change", filterMotorbikes);

/**
 * Strips whitespace and forces uppercase on an input string.
 * @param {string} value
 * @returns {string} Cleaned value
 */
function sanitizeInput(value) {
  return (value || "").replace(/\s+/g, "").toUpperCase();
}

/**
 * Checks for exact [3 Letters][2 Numbers][3 Letters] format.
 * @param {string} plate
 * @returns {boolean} True if matching the specific alphanumeric structure.
 */
function hasSpecificAlphanumericLayout(plate) {
  // Option 1: Modern UK (2 Letters, 2 Numbers, 3 Letters)
  const modernUkRegex = /^[A-Z]{2}[0-9]{2}[A-Z]{3}$/;

  // Option 2: Custom Layout (3 Letters, 2 Numbers, 3 Letters)
  const customFormatRegex = /^[A-Z]{3}[0-9]{2}[A-Z]{3}$/;

  // Return true if it matches either pattern
  return modernUkRegex.test(plate);

  //const specificFormatRegex = /^[A-Z]{3}[0-9]{2}[A-Z]{3}$/;
  //return specificFormatRegex.test(plate);
}

/**
 * Checks if the plate structure adheres to official DVLA positional character constraints.
 * @param {string} plate
 * @returns {boolean} True if structural layouts and character combinations are valid.
 */
function hasValidDvlaCharacters(plate) {
  // For standard 7-character modern plates (e.g., AA11AAA)
  if (plate.length === 7) {
    const areaCode = plate.slice(0, 2);
    const randomSuffix = plate.slice(4, 7);
    if (RESTRICTED_AREA_LETTERS.test(areaCode)) return false;
    if (RESTRICTED_SUFFIX_LETTERS.test(randomSuffix)) return false;
  }

  /*
  if (plate.length === 8) {
    const areaCode = plate.slice(0, 2);
    const randomSuffix = plate.slice(5, 8); // Adjusted slice indices for 8-character string

    if (RESTRICTED_AREA_LETTERS.test(areaCode)) return false;
    if (RESTRICTED_SUFFIX_LETTERS.test(randomSuffix)) return false;
  }
  */
  return true;
}

/**
 * Checks the string against blocked offensive phrases.
 * @param {string} plate
 * @returns {boolean} True if the plate contains no banned substrings.
 */
function hasNoOffensivePhrases(plate) {
  return !BANNED_OFFENSIVE_PHRASES.some((bannedWord) =>
    plate.includes(bannedWord),
  );
}

/**
 * Main Orchestrator: Validates a UK plate against your strict custom layout and DVLA rules.
 * @param {string} rawInput - The raw string from the text input field.
 * @returns {Object} Validation outcome object { isValid: boolean, cleanedValue?: string, error?: string }
 */
function validateUkRegistration(rawInput) {
  const cleanedPlate = sanitizeInput(rawInput);

  // 1. Check for blank input
  if (!cleanedPlate) {
    return { isValid: false, error: "Registration field cannot be blank." };
  }

  // 2. Check specific [3 Letters][2 Numbers][3 Letters] format
  if (!hasSpecificAlphanumericLayout(cleanedPlate)) {
    return { isValid: false, error: "Invalid UK registration format layout." };
  }

  // 3. Check DVLA positional restrictions
  if (!hasValidDvlaCharacters(cleanedPlate)) {
    return {
      isValid: false,
      error:
        "Invalid registration characters (I, Q, or Z restricted in this position).",
    };
  }

  // 4. Check offensive phrases
  if (!hasNoOffensivePhrases(cleanedPlate)) {
    return {
      isValid: false,
      error: "Registration matches a restricted or offensive DVLA pattern.",
    };
  }

  // 5. Success
  return {
    isValid: true,
    cleanedValue: cleanedPlate,
  };
}

function highlightTableRows(table) {
  const rows = document.querySelectorAll(`#${table} tr`);

  rows.forEach((row) => {
    row.addEventListener("mouseover", function () {
      this.style.backgroundColor = "#6c63ff"; //"#e3f2fd";
      //this.style.color = "white";
      this.style.cursor = "pointer";
    });

    row.addEventListener("mouseout", function () {
      this.style.backgroundColor = "";
    });
  });
}

function highlightTableRows() {
  const rows = document.querySelectorAll("#bikeTable tr");

  rows.forEach((row) => {
    row.addEventListener("mouseover", function () {
      this.style.backgroundColor = "#6c63ff"; //"#e3f2fd";
      //this.style.color = "white";
      this.style.cursor = "pointer";
    });

    row.addEventListener("mouseout", function () {
      this.style.backgroundColor = "";
    });
  });
}

document.addEventListener("DOMContentLoaded", function () {
  if (btnRate) {
    btnRate.addEventListener("click", function () {
      calculateMotorbikeRate();
    });
  }

  // highlightTableRows();

  // highlightTableRows("bookingsTable");
});

//const menu = document.getElementById("navigation-items");

const observer = new MutationObserver(() => {
  console.log("MENU CHANGED:", menu.className);
});

observer.observe(menu, {
  attributes: true,
  attributeFilter: ["class"],
});
