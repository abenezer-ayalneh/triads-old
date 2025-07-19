var state = {
    tries: 3,
    playing: false,
    dialog: false,
    score: 0
};

var movingWord;
var hstep;
var wstep;
var stage;
var recovering = false;
var isUsingHint = false;
var score;
var ts;

/* modal divs (global) */

var helpwindow = document.getElementById('help');
var aboutwindow = document.getElementById('about');
var hintwindow = document.getElementById('hintwindow');
;
var userwindow = document.getElementById('user');
var playbutton = document.getElementById('playbutton');
var matte = document.getElementById('matte');
var endscreen = document.getElementById('endscreen');
var mods = document.getElementsByClassName('modal');

var checkTriad;
var allWords = [];

function start() {
    let words = state.words;
    // alert(words);

    state.score = 10;
    score();

    var w = document.getElementById('stage').offsetWidth;
    var h = document.getElementById('stage').offsetHeight;

    wstep = w / 5;
    hstep = h / 8;

    stage = document.getElementById('stage');

//	drawWords(words);


    checkTriad = document.createElement('div');
    checkTriad.innerHTML = 'Check solution';
    checkTriad.classList.add('checkbutton');
//	checkTriad.style.top = hstep * 5;
//	checkTriad.style.left = wstep * 2;
    checkTriad.setAttribute("id", "checkbutton");
    checkTriad.addEventListener('click', function (e) {
        if (state.dialog) {
            console.log('double click');
            return;
        }
        console.log('state.dialog:' + state.dialog);
        state.dialog = true;
        var words = document.getElementsByClassName("word selected");
        var query = ("get.cgi?a=check&t=" + state.sets.join(',') + "&w1=" + encodeURIComponent(words[0].innerHTML) + "&w2=" + encodeURIComponent(words[1].innerHTML) + "&w3=" + encodeURIComponent(words[2].innerHTML));
        // alert (query);
        fetch(query).then((response) => {
            return response.json()
        }).then((data) => {
            if (data.words.length) {
                getKeyword(data);
            } else {
                var ws = document.getElementsByClassName("word selected");
                Array.from(ws).forEach((w) => {
                    w.classList.remove('selected');
                });
                state.tries--;

                if (state.tries <= 0) {
                    finishGame();
                } else {
                    //alert(state.tries + ' more tries');
                    state.score = state.score - 2;
                    score();
                    var tries = 'Oops. ' + state.tries + ' more ';
                    if (state.tries == 1) {
                        tries = tries + 'try'
                    } else {
                        tries = tries + 'tries'
                    }
                    alertMessage({message: tries, type: "wrong"});
                    showTries();
                }
            }
            state.dialog = false;
            checkTriad.style.display = "none";
        })
    })

    stage.append(checkTriad)


    /* About and help-triggers */
    document.getElementById('helptrigger').addEventListener('click', function (e) {
        unModal(helpwindow);
        //	helpwindow.classList.add('visible');
    })

//	document.getElementById('abouttrigger').addEventListener('click', function(e) {
//		unModal(aboutwindow);
//		})

    document.getElementById('usertrigger').addEventListener('click', function (e) {
        getUser();
        unModal(userwindow);
        var txt = document.createElement('P');
        var recover = document.createElement('P');

        txt.innerHTML = `Hello <b>${state.username}</b>. You've played ${state.count} time(s) since you started on ${state.first}. Your average score is ${state.avg}`;

        var usr = encodeURIComponent(state.username);
        var key = encodeURIComponent(state.key);
        var lok = document.location.href;
        recover.innerHTML = `Triads has no login function. We store your username in a cookie. If you want to continue on another device, or to make sure you don't lose your account, save this link somewhere safe:<br>${lok}?a=recover&u=${usr}&k=${key}<br>`;
        var btn = document.createElement('button');


        btn.innerHTML = 'Close';
        btn.addEventListener('click', function () {
            // document.getElementById('user').classList.remove('visible');
            unModal();
        })


        userwindow.innerHTML = "";
//		userWindow.append(txt, recover, btn, playparagraph);
        userwindow.append(txt, recover, btn);


        document.getElementById('user').classList.add('visible');
    })

    var okbuttons = document.querySelectorAll(".okbutton");
    okbuttons.forEach(function (ok) {
        ok.addEventListener('click', function (e) {
//			e.target.parentElement.classList.remove('visible');
            unModal();
        })
    })

    // Hint-trigger
    document.getElementById('hint').addEventListener('click', function (e) {
        askAboutHint();
    })


    playbutton.addEventListener('click', function (e) {
        startPlay();
        Array.from(mods).forEach((m) => {
            m.classList.remove('visible');
        });
    })

    matte.addEventListener('click', function (e) {
        if (state.username) {
            unModal();
        }
    });


    document.getElementById('stage').style.display = 'block';
    unModal();

} // /start


function unModal(wdw) {
    Array.from(mods).forEach((m) => {
        m.classList.remove('visible');
    });
    // Check # of plays?
    if (wdw) {
        matte.classList.add('on');
        wdw.classList.add('visible')
    } else if (state.playing == false) {
        matte.classList.remove('on');
        playbutton.classList.add('visible');
    } else {
        matte.classList.remove('on');
    }
}

function getUser() {
    state.username = localStorage.getItem("user");
    state.key = localStorage.getItem("key");
//	if (! state.username && ! recovering) {
    if (!state.username) {

        var query = ("get.cgi?a=createUsername");

        fetch(query).then((response) => {
            return response.json()
        }).then((data) => {
            if (data.username) {
                username = data.username;

                var userWindow = document.getElementById('user');
                var txt = document.createElement('P');
                var form = document.createElement('form');

                txt.innerHTML = "Hello stranger!<br>I don't think we've met. Will you be happy to go by «" + username + "»? You can enter a different name in the box below<br>";
                txt.innerHTML += "<form><input type='text' name='username' id='newusername' placeholder='Username' value='" + username + "'></form>";
                // txt.innerHTML += "<input type='submit' value='Set username' onClick=\"document.getElementById('user').classList.remove('visible');return false;\"></form>";

                var btn = document.createElement('button');
                btn.innerHTML = 'Set username';
                btn.addEventListener('click', function () {
                    var un = document.getElementById('newusername').value;
                    var query = ("get.cgi?a=setUsername&un=" + encodeURIComponent(un));
                    fetch(query).then((response) => {
                        return response.json();
                    }).then((data) => {
                        if (data.error) {
                            alert(data.error);
                        } else {
                            document.getElementById('usertrigger').innerHTML = data.username;
                            state.username = data.username;
                            state.key = data.key;
                            //document.cookie = "user=" + username + ";key=" + data.key;
                            localStorage.setItem("user", data.username);
                            localStorage.setItem("key", data.key);
                            document.getElementById('user').classList.remove('visible');
                        }
                    })
                })
                userWindow.append(txt, btn);
                //document.getElementById('user').classList.add('visible');
                unModal(userwindow);
            }
        })

    } else {
//		state.username = username;
//		state.key = getCookie('key');

        var query = ("get.cgi?a=userInfo&un=" + state.username + "&ts=" + Date.now());
        fetch(query).then((response) => {
            return response.json()
        }).then((data) => {
            if (data) {
                state.count = data.count || 0;
                // state.avg   = data.avg || "incalculable";
                if (data.avg) {
                    state.avg = Number.parseFloat(data.avg).toFixed(2)
                } else {
                    state.avg = "incalculable"
                }
                state.first = data.first || "just now";
                state.today = data.today;
            }
        })
        document.getElementById('usertrigger').innerHTML = state.username;
    }
}

function askAboutHint() {
    var hintwdw = document.getElementById('hintwindow');
    hintwdw.innerHTML = '';

    if (state.tries > 0) {
        var ask = document.createElement('p');
        ask.innerHTML = "Are you sure you want a hint. It will cost you one 'try'";
        var btn = document.createElement('button');
        btn.innerHTML = "Yes";
        var nobtn = document.createElement('button');
        nobtn.innerHTML = "Cancel";
        btn.addEventListener('click', function () {
            hintwdw.classList.remove('visible');
            state.score = state.score - 2;
            score();
            showHint();
        });
        nobtn.addEventListener('click', function () {
            hintwdw.innerHTML = '';
            hintwdw.classList.remove('visible');
        })
        hintwdw.append(ask, btn, nobtn);
    } else {
        var ask = document.createElement('p');
        ask.innerHTML = "Sorry. You're all out of hints. Now solve the puzzle or admit defeat!";

        var yieldbtn = document.createElement('button');
        yieldbtn.innerHTML = "I yield";
        yieldbtn.addEventListener('click', function () {
            hintwdw.innerHTML = '';
            hintwdw.classList.remove('visible');
            finishGame();
        })
        var nobtn = document.createElement('button');
        nobtn.innerHTML = "Cancel";
        nobtn.addEventListener('click', function () {
            hintwdw.innerHTML = '';
            hintwdw.classList.remove('visible');
        })
        hintwdw.append(ask, yieldbtn, nobtn);
    }
    hintwdw.classList.add('visible');
}


function score() {
    document.getElementById('scoretrigger').innerHTML = 'Score ' + state.score;
}

function showHint() {
    // alert('hint is given');
    var query = ("get.cgi?a=hint&play=" + state.play + "&t=" + state.sets.join(','));
    fetch(query).then((response) => {
        return response.json();
    }).then((data) => {
        // Un-select all words
        isUsingHint = true;
        allWords.forEach(function (w) {
            w.classList.remove('selected')
        });

        // Final set -- hint is first character of keyword
        if (state.sets.length == 1) {
            data.showFirst = true;
        }
        var ws = document.getElementsByClassName("word");
        data.words.forEach(function (word) {
            var found = false; // Needed in case the same word appears more than once
            Array.from(ws).forEach((w) => {
                if (w.innerHTML === word && !found) {
                    w.classList.add('selected');
                    found = true;
                }
            });
        })
//			alert(JSON.stringify(data))
        getKeyword(data);
        state.tries--;
        if (state.tries == 0) {
            document.getElementById('hint').style.display = 'none';
        }
//			alert(state.tries + ' more tries');
        showTries();
    })
}

function getKeyword(data) {
    var tid = data.tid;
    document.getElementById('innerFinal').innerHTML = '';
    fetch("get.cgi?a=final&tid=" + tid).then((response) => {
        return response.json();
    }).then((letterdata) => {
        var letters = letterdata.letters.split('');
        var letterbox = document.getElementById('innerFinal');
        while (letter = letters.shift()) {
            var box = document.createElement('input');
            box.classList.add('letter');
            box.maxLength = 1;
            if (!letter == " ") {
                box.classList.add('underline');
            }
            box.addEventListener('input', function (event) {
//				box.addEventListener('keydown', function(event) {
//				    var key = event.keyCode || event.charCode;
//				    if( key == "Backspace" ) { prevBox(box); }
//					else {  }
                nextBox(event.target);
            });
            letterbox.append(box);
        }

        // If final triads, we should also have the first letter
//			if (state.sets.length == 1) {
        if (data.showFirst) {
            document.querySelectorAll("#final .letter")[0].value = letterdata.first;
            document.querySelectorAll("#final .letter")[1].focus();
        } else {
            document.querySelectorAll("#final .letter")[0].focus();
        }
        var btn = document.createElement('button');
        btn.innerHTML = "Check";
        btn.addEventListener('click', function (e) {
            var word = '';
            allLetters = document.getElementsByClassName('letter');
            var finished = true;
            Array.from(allLetters).forEach(function (elm) {
                word = word + elm.value;
                if (elm.value == '') {
                    finished = false;
                }
            });
            // alert('word: ' + word + ', tid: ' + tid);
            if (finished) {
                checkKeyword(tid, word, data);
            }
            //verifyCommon(word, tid);
        })
        letterbox.append(btn);
        var clr = document.createElement('button');
        clr.innerHTML = "Clear";
        clr.addEventListener('click', function (e) {
            var word = '';
            allLetters = document.getElementsByClassName('letter');
            Array.from(allLetters).forEach(function (elm) {
                elm.value = '';
            });
            document.querySelectorAll("#final .letter")[0].focus();
        })
        letterbox.append(clr);

        document.getElementById('final').classList.add('visible');
    })
}

function checkKeyword(tid, word, data) {
    fetch("get.cgi?a=checkfinal&play=" + state.play + "&tid=" + tid + '&word=' + word).then((response) => {
        return response.json();
    }).then((finaldata) => {
        if (finaldata.status == "Correct") {
//				allCorrect(data);
            allCorrect(finaldata);
//				alertMessage({ message: 'Correct', type: "right" });
        } else {
            document.getElementById('innerFinal').innerHTML = '';
            document.getElementById('final').classList.remove('visible');
            // If we got here by using a hint, this try is "free"
            if (!isUsingHint) {
                state.tries--;
                state.score = state.score - 2;
                score();
            }

            if (state.tries <= 0) {
                finishGame();
            }
                // Richard asked to take out the animation on right and wrong answers,
            // to reinstate it change "wrng" to "wrong"

            else {
                var tries;
                if (state.tries == 1) {
                    tries = "try"
                } else {
                    tries = "tries"
                }
                alertMessage({message: state.tries + ' more ' + tries, type: "wrong"});
                // state.score = state.score -2;
                // score();
                var ws = document.getElementsByClassName("word selected");
                Array.from(ws).forEach((w) => {
                    w.classList.remove('selected');
                });
                showTries();
            }
        }
        isUsingHint = false; // "Free" check no longer valid
    })
}


function finishGame() {
    var graphics;
    var message;
    if (state.tries <= 0 && state.sets.length > 0) {

        // Did the user finish anything?
        // if (state.sets.lenght == 1) { state.score = 4 }
        // else if (state.sets.length == 2) { state.score = 2; }
        // else { state.score = 0 }
        score();

        gamestate = "lose";
        message = "Nice Try! Play Again?<br>Score: " + state.score
    } else {
        gamestate = "win";
        message = "Congratulations! You win!<br>Score: " + state.score;
    }

    // Update backend score
    var query = ("get.cgi?a=setScore&play=" + state.play + "&s=" + state.score + '&un=' + state.username);
    fetch(query);

    allWords.forEach(function (wd) {
        wd.remove();
    })

    endscreen.classList.remove('win');
    endscreen.classList.remove('lose');
    endscreen.classList.add(gamestate);
    document.getElementById('checkbutton').style.display = "none";

    unModal(endscreen);
    state.playing = false;
    // Double the fun
    alertMessage({message: message, type: gamestate, duration: 3});

    setTimeout(() => {
        unModal();
        document.getElementById('solutions').innerHTML = ""
    }, 3000);

    playbutton.innerHTML = 'Play Again';

}


function alertMessage(msg) {
    msg = msg || {};
    var message = msg.message || 'Important!';
    var type = msg.type || 'right';
    var duration = msg.duration || 3;

    console.log(msg);

    document.getElementById('message').innerHTML = message;
    document.getElementById('overlay').classList.add(type);
    document.getElementById('message').classList.add(type);

    setTimeout(() => {
        alertMessageCleanup()
    }, duration * 1000);
//	setTimeout(() => { alertMessageCleanup(msg) },  duration * 20000 );

}

function alertMessageCleanup() {
    document.getElementById('message').innerHTML = '';
    document.getElementById('overlay').setAttribute("class", "")
    document.getElementById('message').setAttribute("class", "")
}

function allCorrect(data) {
    var showResult = document.createElement('P');
    var solutions = document.getElementById('solutions');
    data.words.forEach((word) => {
        var aWord = document.createElement('span');
        aWord.innerHTML = word;
        aWord.classList.add('solutionword');
        showResult.append(aWord);
    });
    solutions.append(showResult);

    var ws = document.getElementsByClassName("word selected");
    Array.from(ws).forEach((w) => {
        w.classList.remove('selected');
        w.classList.add('finished');
    });

    // Remove the triad from our sets
    state.sets.splice(state.sets.indexOf(data.tid), 1);
    document.getElementById('innerFinal').innerHTML = '';
    document.getElementById('final').classList.remove('visible');

    if (state.sets.length == 0) {
        finishGame();
    } else {
        // to reinstate the animation change "rght" to "right"
        alertMessage({message: 'Correct', type: "right"});
    }
}


function nextBox(box) {
    var next = box.nextSibling;
    if (next.classList.contains('letter')) {
        next.focus();
        next.select();
    }
}

/*
function prevBox(box) {
	box.value = "";
	var prev = box.prevSibling;
	if (prev.classList.contains('letter')) { prev.focus(); prev.select(); }
	}
*/

function startPlay() {
    ts = Date.now(); // Used to ensure some calls will not be cached
    fetch("get.cgi?a=triads&un=" + encodeURIComponent(state.username) + "&ts=" + ts).then((response) => {
        return response.json();
    }).then((data) => {
        state.words = data.words;
        state.sets = data.sets;
        state.play = data.play;
        state.playing = true;
        state.tries = 3;
        state.score = 10;
        score();
//		alert(JSON.stringify(data));
        drawWords(state.words);
        showTries();
    })
    document.getElementById('hint').style.display = 'block';
}

function drawWords(words) {

    var tick = 1;
    var htick = 1;

    words.forEach(function (word) {
        var elm = document.createElement('span');
        elm.classList.add('word');
        elm.classList.add('word' + tick)
        elm.innerHTML = word;
        elm.addEventListener('click', function (evt) {
            checkWord(evt);
        })
//		elm.style.left = (wstep * tick);
//		elm.style.top = hstep + (hstep * htick);


        // new row;
        tick++;
//		if (tick == 4) { tick = 1; htick ++; }

        allWords.push(elm);
        stage.append(elm);

    })

}

function showTries() {
    var elements = document.getElementById('tries').children
    for (let n = 3; n > 0; n--) {
        if (n > state.tries) {
            elements[(3 - n)].classList.add('missed')
        } else {
            elements[(3 - n)].className = "";
        }
    }
}


function drawSlots() {
    let solutions = document.getElementById('solutions');
    for (let n = 1; n <= 12; n++) {
        let slot = document.createElement('div');
        slot.dataset.n = n;
        // slot.addEventListener('drop', function() { alert('dropped on ' + i)})
        slot.classList.add('slot');
        solutions.append(slot);
    }
}


function dragstart(e) {
    movingWord = e.target;
    // alert('picked ' + elm.innerHTML);
}

function dragend(e) {
    alert('dropped ' + e.target.innerHTML);
}

function checkWord(evt) {
    var word = evt.target;
    if (word.classList.contains('selected')) {
        word.classList.remove('selected');
    } else if (document.querySelectorAll('.word.selected').length < 3) {
        word.classList.add('selected');
    }
    // Do we have three selected words
    var words = document.getElementsByClassName("word selected")
    //alert(words.length);
    if (words.length == 3) {
        checkTriad.style.display = "block";
    } else {
        checkTriad.style.display = "none";
    }
}

function getCookie(name) {
    const value = `; ${document.cookie}`;
    const parts = value.split(`; ${name}=`);
    if (parts.length === 2) return parts.pop().split(';').shift();
}


// Recover username?
const queryString = window.location.search;
if (queryString.length) {
    recovering = true;
    //https://apps1.jpg.no/mathias/triads/get.cgi?a=recover&u=${usr}&k=${key}
    // https://apps1.jpg.no/mathias/triads/?a=recover&u=HeartyLlama14&k=35DKA5RsSqi6
    var params = new URLSearchParams(queryString);
    if (params.get('a') == "recover" && params.get('u') && params.get('k')) {

        var query = ("get.cgi?a=verify&un=" + encodeURIComponent(params.get('u')) + '&key=' + params.get('k'));
        fetch(query).then((response) => {
            return response.json();
        }).then((data) => {
            if (data.error) {
                alert(data.error);
            } else {
                document.getElementById('usertrigger').innerHTML = data.username;
                state.username = data.username;
                state.key = data.key;
                //document.cookie = "user=" + username + ";key=" + data.key;
                localStorage.setItem("user", data.username);
                localStorage.setItem("key", data.key);
                document.getElementById('user').classList.remove('visible');

                // get rid of the query string
                window.location.search = '';
                getUser();
            }
        })
    }
} else {
    getUser();
}


// dynamically load stylesheet, "balloons" is default
var style = localStorage.getItem("style") || "balloons";

document.getElementsByTagName('head')[0].insertAdjacentHTML(
    'beforeend',
    '<link rel="stylesheet" href="' + style + '/style.css" />');


document.addEventListener("DOMContentLoaded", function (event) {
//	fetch("get.cgi?a=triads").then((response) => {
//		return response.json();
//		}).then((data) => {
//		state.words = data.words;
//		state.sets = data.sets;
//		alert(JSON.stringify(data));
//		start();
//		})
    start();
})


