const expreess = require('express');
const cors = require('cors');

const app = expreess();

app.use(cors());
app.use(expreess.json());

app.get("/health", (req, res) => {
    res.status(200).json({ status: "ok" });
});


const PORT = process.env.PORT || 5000;
app.listen(PORT, () => {
    console.log(`Server is running on port ${PORT}`);
});