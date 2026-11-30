// Procedures globales du projet
//# sourceMappingURL=data:application/json;base64,eyJ2ZXJzaW9uIjozLCJ4X3Bjc29mdF9ub21fbG9naXF1ZSI6IkJyb3dzZXJQcm9jZWR1cmVzIiwieF9wY3NvZnRfdHlwZV9sb2dpcXVlIjoiNjU1MzkiLCJ4X3Bjc29mdF9pZF9lbnNlbWJsZSI6IjU3NjE4MjQ4MTM3MjMyMjE4NzQiLCJtYXBwaW5ncyI6IkEifQ==
function ScrollTop()
{
	window.scrollTo(0,0);
}
function pAbrirNovaAba()
{
	window.open(arguments[0], "_blank");
}
//PROCEDURE pAbrirNovaAba(sUrl is string)
function pExibeurl()
{
	const { protocol, host } = window.location;
	return `${protocol}//${host}/`;
}
